"""
AI Avatar Studio — Modal.com backend
─────────────────────────────────────
Deploy once:   modal deploy backend/modal_app.py
Modal prints a permanent HTTPS URL like:
  https://your-org--ai-avatar-studio-avatarbackend-web.modal.run

Paste that URL into the Studio frontend's ⚙ Backend settings.
Free $30/month credits ≈ 60+ hours of T4 GPU time.
"""

from __future__ import annotations
import os, uuid, time, subprocess, wave, struct, math, logging, shutil
from pathlib import Path

import modal
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("avatar_studio")

# ── Modal application ───────────────────────────────────────────────────
app = modal.App("ai-avatar-studio")

# Persistent volumes — survive container restarts
model_vol  = modal.Volume.from_name("avatar-studio-models",  create_if_missing=True)
output_vol = modal.Volume.from_name("avatar-studio-outputs", create_if_missing=True)

MODEL_MNT  = "/mnt/models"    # model weights cache
OUTPUT_MNT = "/mnt/outputs"   # finished videos
UPLOAD_DIR = "/tmp/uploads"   # ephemeral (only needed during pipeline)
TEMP_DIR   = "/tmp/pipeline"
SADTALKER  = "/opt/SadTalker"

# ── Container image ─────────────────────────────────────────────────────
image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install(
        "ffmpeg", "libsndfile1", "libgl1-mesa-glx",
        "libglib2.0-0", "git", "curl",
    )
    .pip_install(
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0",
        "python-multipart==0.0.6",
        "aiofiles==23.2.1",
        "Pillow==10.3.0",
        "numpy==1.26.4",
        "ffmpeg-python==0.2.0",
        "pydantic==2.5.0",
        # Coqui XTTS-v2 voice cloning (non-commercial license — see README)
        "TTS",
    )
    .run_commands(
        # Clone SadTalker lipsync engine into the image
        f"git clone --depth 1 https://github.com/OpenTalker/SadTalker {SADTALKER}",
        f"pip install -q -r {SADTALKER}/requirements.txt",
        "echo 'SadTalker cloned.'",
    )
)

# ── FastAPI app (runs inside the Modal container) ───────────────────────
web_app = FastAPI(title="AI Avatar Studio", version="1.0.0")
web_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory job store — persists while the warm container is alive.
# With keep_warm=1, one container handles all requests in order.
_jobs: dict = {}
_tts_model  = None   # loaded once at startup


# ── Upload endpoints ─────────────────────────────────────────────────────
ALLOWED_IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_AUDIO = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"}


def _save_upload(file: UploadFile, dest_dir: str, allowed: set) -> str:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, f"Unsupported file type: {suffix}")
    name = uuid.uuid4().hex + suffix
    dest = os.path.join(dest_dir, name)
    with open(dest, "wb") as f:
        f.write(file.file.read())
    return dest


@web_app.post("/api/upload/photo")
async def upload_photo(file: UploadFile = File(...)):
    return {"path": _save_upload(file, UPLOAD_DIR, ALLOWED_IMAGE)}


@web_app.post("/api/upload/voice")
async def upload_voice(file: UploadFile = File(...)):
    return {"path": _save_upload(file, UPLOAD_DIR, ALLOWED_AUDIO)}


# ── Generate endpoint ────────────────────────────────────────────────────
class GenerateRequest(BaseModel):
    photo_path:   str
    voice_path:   str
    script:       str
    template:     str = "minimal_pro"
    title:        str = ""
    enhance_face: bool = True
    head_motion:  str = "natural"   # still | natural | expressive


@web_app.post("/api/generate/")
async def generate(req: GenerateRequest, bg: BackgroundTasks):
    for label, path in [("photo", req.photo_path), ("voice", req.voice_path)]:
        if not os.path.exists(path):
            raise HTTPException(400, f"{label} file not found: {path}")
    if not req.script.strip():
        raise HTTPException(400, "Script is empty")

    jid = uuid.uuid4().hex
    _jobs[jid] = {
        "id": jid, "status": "queued", "progress": 0,
        "stage": "Waiting…", "created_at": time.time(),
        "output_path": None, "error": None,
    }
    bg.add_task(_run_pipeline, jid, req.model_dump())
    return {"job_id": jid}


# ── Job status + download endpoints ─────────────────────────────────────
@web_app.get("/api/jobs/{jid}")
def get_job(jid: str):
    j = _jobs.get(jid)
    if not j:
        raise HTTPException(404, "Job not found")
    return j


@web_app.get("/api/jobs/{jid}/download")
def download_video(jid: str):
    j = _jobs.get(jid)
    if not j:
        raise HTTPException(404)
    if j["status"] != "done":
        raise HTTPException(400, "Not ready")
    path = j.get("output_path", "")
    if not os.path.exists(path):
        raise HTTPException(404, "Output file missing")
    return FileResponse(path, media_type="video/mp4",
                        filename=os.path.basename(path))


@web_app.get("/health")
def health():
    return {
        "status": "ok",
        "ffmpeg":    bool(shutil.which("ffmpeg")),
        "sadtalker": os.path.exists(f"{SADTALKER}/checkpoints"),
        "tts":       _tts_model is not None,
    }


# ── Pipeline ─────────────────────────────────────────────────────────────
def _upd(jid: str, **kw):
    _jobs[jid].update(kw)


def _run_pipeline(jid: str, req: dict):
    try:
        _upd(jid, status="running", progress=5, stage="Starting pipeline…")
        run_dir = os.path.join(TEMP_DIR, jid)
        os.makedirs(run_dir, exist_ok=True)

        # Step 1 — Voice synthesis
        _upd(jid, progress=15, stage="Cloning voice and synthesising speech…")
        speech = os.path.join(run_dir, "speech.wav")
        _voice_clone(req["voice_path"], req["script"], speech)
        _upd(jid, progress=35, stage="Speech ready ✓")

        # Step 2 — SadTalker lipsync
        _upd(jid, progress=40, stage="Generating lip-synced talking head…")
        sad_out = os.path.join(run_dir, "sadtalker_out")
        os.makedirs(sad_out, exist_ok=True)
        raw_video = _sadtalker(
            photo=req["photo_path"],
            audio=speech,
            out_dir=sad_out,
            motion=req.get("head_motion", "natural"),
            enhance=req.get("enhance_face", True),
        )
        _upd(jid, progress=80, stage="Lipsync done ✓")

        # Step 3 — Template overlay
        _upd(jid, progress=85, stage=f"Applying '{req['template']}' template…")
        final = os.path.join(OUTPUT_MNT, f"avatar_{jid}.mp4")
        _apply_template(raw_video, req.get("template", "minimal_pro"),
                        req.get("title", ""), final)
        output_vol.commit()   # flush to persistent volume

        _upd(jid, progress=100, stage="Done ✓",
             status="done", output_path=final, finished_at=time.time())

    except Exception as exc:
        import traceback
        logger.error("Pipeline error: %s\n%s", exc, traceback.format_exc())
        _upd(jid, status="error", stage=f"Error: {exc}", error=str(exc))


# ── Voice service ─────────────────────────────────────────────────────────
def _voice_clone(voice_sample: str, script: str, out: str):
    global _tts_model
    if _tts_model is None:
        logger.warning("TTS not loaded — using mock tone")
        _mock_wav(out)
        return
    _tts_model.tts_to_file(
        text=script, speaker_wav=voice_sample,
        language="en", file_path=out,
    )


def _mock_wav(path: str):
    sr, dur = 44100, 5
    n = sr * dur
    with wave.open(path, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        data = [int(800 * math.sin(2 * math.pi * 440 * i / sr)) for i in range(n)]
        wf.writeframes(struct.pack(f"<{n}h", *data))


# ── SadTalker lipsync ─────────────────────────────────────────────────────
def _sadtalker(photo, audio, out_dir, motion="natural", enhance=True) -> str:
    preprocess = {"still": "crop", "natural": "full", "expressive": "extcrop"}.get(motion, "full")
    cmd = [
        "python", f"{SADTALKER}/inference.py",
        "--driven_audio",  audio,
        "--source_image",  photo,
        "--result_dir",    out_dir,
        "--preprocess",    preprocess,
        "--checkpoint_dir", f"{SADTALKER}/checkpoints",
        "--config_path",   f"{SADTALKER}/src/config/facerender.yaml",
    ]
    if motion == "still":
        cmd.append("--still")
    if enhance:
        cmd += ["--enhancer", "gfpgan"]

    result = subprocess.run(cmd, capture_output=True, text=True, cwd=SADTALKER)
    if result.returncode != 0:
        raise RuntimeError(f"SadTalker failed:\n{result.stderr[-2000:]}")

    for f in sorted(os.listdir(out_dir)):
        if f.endswith(".mp4"):
            return os.path.join(out_dir, f)
    raise FileNotFoundError("SadTalker produced no MP4")


# ── FFmpeg template service ───────────────────────────────────────────────
def _ffrun(args: list, out: str) -> str:
    cmd = ["ffmpeg", "-y"] + args + [out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{r.stderr[-2000:]}")
    return out


def _apply_template(video: str, template: str, title: str, out: str) -> str:
    t = title.replace("'", "\\'")
    vf_map = {
        "minimal_pro": (
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0a0a14,"
            "drawbox=x=0:y=ih-80:w=iw:h=80:color=0x7c3aed@0.85:t=fill,"
            f"drawtext=text='{t}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=h-56"
        ),
        "social_burst": (
            "scale=1080:1080:force_original_aspect_ratio=decrease,"
            "pad=1080:1080:(ow-iw)/2:(oh-ih)/2:color=0x1a0533,"
            "drawbox=x=0:y=0:w=iw:h=12:color=0xf472b6:t=fill,"
            "drawbox=x=0:y=ih-12:w=iw:h=12:color=0xf472b6:t=fill,"
            "drawbox=x=0:y=0:w=12:h=ih:color=0xf472b6:t=fill,"
            "drawbox=x=iw-12:y=0:w=12:h=ih:color=0xf472b6:t=fill,"
            f"drawtext=text='{t}':fontcolor=white:fontsize=40:x=(w-tw)/2:y=h-70:"
            "box=1:boxcolor=0xf472b6@0.7:boxborderw=12"
        ),
        "corporate": (
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0xf8fafc,"
            "drawbox=x=0:y=ih-6:w=iw:h=6:color=0x2563eb:t=fill,"
            f"drawtext=text='{t}':fontcolor=0x1e293b:fontsize=38:x=60:y=h-70"
        ),
        "podcast": (
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0f0f1a,"
            "drawbox=x=0:y=ih-100:w=iw:h=100:color=0x0f0f1a:t=fill,"
            f"drawtext=text='{t}':fontcolor=0x22d3ee:fontsize=34:x=(w-tw)/2:y=h-72:"
            "box=1:boxcolor=0x0f0f1a:boxborderw=8"
        ),
        "news_anchor": (
            "scale=1920:1080:force_original_aspect_ratio=decrease,"
            "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0f172a,"
            "drawbox=x=0:y=ih-60:w=iw:h=60:color=0xef4444:t=fill,"
            f"drawtext=text='{t} | {t}':fontcolor=white:fontsize=30:"
            "x=iw-mod(t*300\\,iw+tw):y=h-45"
        ),
    }
    vf = vf_map.get(template, vf_map["minimal_pro"])
    return _ffrun(["-i", video, "-vf", vf, "-c:a", "copy", "-movflags", "+faststart"], out)


# ── Modal class: container lifecycle + ASGI mount ───────────────────────
@app.cls(
    image=image,
    gpu="T4",
    volumes={
        MODEL_MNT:  model_vol,
        OUTPUT_MNT: output_vol,
    },
    timeout=600,       # 10-min max per request (long pipeline)
    keep_warm=1,       # keep one container warm → ~0 cold-start latency
    allow_concurrent_inputs=10,
)
class AvatarBackend:

    @modal.enter()
    def startup(self):
        """
        Runs once when the container starts.
        Downloads / restores model weights, pre-loads TTS.
        """
        global _tts_model

        for d in [UPLOAD_DIR, TEMP_DIR, OUTPUT_MNT]:
            os.makedirs(d, exist_ok=True)

        # ── SadTalker checkpoints ────────────────────────────────────
        ckpt_vol  = Path(MODEL_MNT) / "sadtalker_checkpoints"
        ckpt_live = Path(SADTALKER) / "checkpoints"

        if ckpt_vol.exists() and any(ckpt_vol.iterdir()):
            logger.info("SadTalker checkpoints: loading from volume cache…")
            if not ckpt_live.exists():
                ckpt_live.symlink_to(ckpt_vol)
        else:
            logger.info("SadTalker: downloading checkpoints (~700 MB, one-time only)…")
            subprocess.run(
                ["bash", f"{SADTALKER}/scripts/download_models.sh"],
                cwd=SADTALKER, check=True,
            )
            ckpt_vol.mkdir(parents=True, exist_ok=True)
            for f in ckpt_live.iterdir():
                shutil.copy2(str(f), str(ckpt_vol / f.name))
            model_vol.commit()
            logger.info("SadTalker checkpoints cached to volume.")

        # ── XTTS-v2 voice model ──────────────────────────────────────
        # Set TTS_HOME so Coqui caches weights in the persistent volume
        os.environ["TTS_HOME"]          = MODEL_MNT
        os.environ["COQUI_TOS_AGREED"]  = "1"

        try:
            from TTS.api import TTS  # noqa
            logger.info("Loading XTTS-v2 (first run downloads ~2 GB)…")
            _tts_model = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
            model_vol.commit()
            logger.info("XTTS-v2 ready.")
        except Exception as e:
            logger.warning("XTTS-v2 failed to load: %s — videos will use mock audio.", e)
            _tts_model = None

    @modal.asgi_app()
    def web(self):
        """Return the FastAPI ASGI app."""
        return web_app
