#!/usr/bin/env python3
"""
AI Avatar Studio — single-file backend for Google Colab.
Run via the colab/AI_Avatar_Studio_Backend.ipynb notebook.

All the same pipeline as the multi-file backend, condensed for easy Colab deployment.
"""

import os, uuid, time, threading, subprocess, wave, struct, math, logging, shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("avatar_studio")

# ── Paths ───────────────────────────────────────────────────────────────
BASE_DIR      = Path(os.environ.get("STUDIO_DIR", "/content/avatar_studio"))
UPLOAD_DIR    = BASE_DIR / "uploads"
OUTPUT_DIR    = BASE_DIR / "outputs"
TEMP_DIR      = BASE_DIR / "temp"
SADTALKER_DIR = Path(os.environ.get("SADTALKER_DIR", "/content/SadTalker"))
VOICE_BACKEND = os.environ.get("VOICE_BACKEND", "xtts")   # xtts | mock

for d in [UPLOAD_DIR, OUTPUT_DIR, TEMP_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── App ─────────────────────────────────────────────────────────────────
app = FastAPI(title="AI Avatar Studio (Colab)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")

jobs: dict = {}

# ── Upload routes ────────────────────────────────────────────────────────
ALLOWED_IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_AUDIO = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".webm"}


def _save(file: UploadFile, dest_dir: Path, allowed: set) -> str:
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, f"Unsupported type {suffix}")
    name = uuid.uuid4().hex + suffix
    dest = dest_dir / name
    with open(dest, "wb") as f:
        f.write(file.file.read())
    return str(dest)


@app.post("/api/upload/photo")
async def upload_photo(file: UploadFile = File(...)):
    return {"path": _save(file, UPLOAD_DIR, ALLOWED_IMAGE)}


@app.post("/api/upload/voice")
async def upload_voice(file: UploadFile = File(...)):
    return {"path": _save(file, UPLOAD_DIR, ALLOWED_AUDIO)}


# ── Generate route ───────────────────────────────────────────────────────
class GenerateRequest(BaseModel):
    photo_path:   str
    voice_path:   str
    script:       str
    template:     str = "minimal_pro"
    title:        str = ""
    enhance_face: bool = True
    head_motion:  str = "natural"
    output_format: str = "mp4"


@app.post("/api/generate/")
async def generate(req: GenerateRequest, bg: BackgroundTasks):
    for label, path in [("photo", req.photo_path), ("voice", req.voice_path)]:
        if not os.path.exists(path):
            raise HTTPException(400, f"{label} not found: {path}")
    if not req.script.strip():
        raise HTTPException(400, "Script is empty")
    jid = uuid.uuid4().hex
    jobs[jid] = {"id": jid, "status": "queued", "progress": 0,
                 "stage": "Waiting…", "created_at": time.time(),
                 "output_path": None, "error": None}
    bg.add_task(_run_pipeline, jid, req.dict())
    return {"job_id": jid}


# ── Job routes ───────────────────────────────────────────────────────────
@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404)
    return jobs[job_id]


@app.get("/api/jobs/{job_id}/download")
def download_job(job_id: str):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(404)
    if job["status"] != "done":
        raise HTTPException(400, "Not ready")
    path = job["output_path"]
    if not path or not os.path.exists(path):
        raise HTTPException(404, "File missing")
    return FileResponse(path, media_type="video/mp4",
                        filename=os.path.basename(path))


@app.get("/health")
def health():
    return {"status": "ok", "ffmpeg": bool(shutil.which("ffmpeg")),
            "sadtalker": SADTALKER_DIR.exists(), "voice_backend": VOICE_BACKEND}


# ── Pipeline ─────────────────────────────────────────────────────────────
def _upd(jid, **kw):
    jobs[jid].update(kw)


def _run_pipeline(jid: str, req: dict):
    try:
        _upd(jid, status="running", progress=5, stage="Starting…")

        run_dir = TEMP_DIR / jid
        run_dir.mkdir(parents=True, exist_ok=True)

        # Step 1 — Voice synthesis
        _upd(jid, progress=15, stage="Cloning voice and synthesising speech…")
        speech = str(run_dir / "speech.wav")
        _voice_clone(req["voice_path"], req["script"], speech)
        _upd(jid, progress=35, stage="Speech ready ✓")

        # Step 2 — SadTalker lipsync
        _upd(jid, progress=40, stage="Generating lip-synced talking head…")
        sad_out = run_dir / "sadtalker_out"
        sad_out.mkdir(exist_ok=True)
        raw_video = _sadtalker(
            photo=req["photo_path"], audio=speech,
            out_dir=str(sad_out),
            motion=req.get("head_motion", "natural"),
            enhance=req.get("enhance_face", True),
        )
        _upd(jid, progress=80, stage="Lipsync done ✓")

        # Step 3 — Template overlay
        _upd(jid, progress=85, stage=f"Applying template '{req['template']}'…")
        final = str(OUTPUT_DIR / f"avatar_{jid}.mp4")
        _apply_template(raw_video, req.get("template", "minimal_pro"),
                        req.get("title", ""), final)
        _upd(jid, progress=100, stage="Done ✓",
             status="done", output_path=final, finished_at=time.time())

    except Exception as e:
        import traceback
        logger.error("Pipeline error: %s\n%s", e, traceback.format_exc())
        _upd(jid, status="error", stage=f"Error: {e}", error=str(e))


# ── Voice service ────────────────────────────────────────────────────────
_tts_model = None


def _voice_clone(voice_sample: str, script: str, output: str):
    global _tts_model
    if VOICE_BACKEND == "mock":
        _mock_wav(output)
        return
    try:
        from TTS.api import TTS
    except ImportError:
        logger.warning("TTS not installed, falling back to mock voice")
        _mock_wav(output)
        return
    if _tts_model is None:
        logger.info("Loading XTTS-v2 (first time downloads ~2 GB)…")
        _tts_model = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
    _tts_model.tts_to_file(text=script, speaker_wav=voice_sample,
                           language="en", file_path=output)


def _mock_wav(path: str):
    sr, dur = 44100, 5
    n = sr * dur
    with wave.open(path, "w") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        data = [int(800 * math.sin(2 * math.pi * 440 * i / sr)) for i in range(n)]
        wf.writeframes(struct.pack(f"<{n}h", *data))


# ── SadTalker service ────────────────────────────────────────────────────
def _sadtalker(photo, audio, out_dir, motion="natural", enhance=True) -> str:
    if not SADTALKER_DIR.exists():
        raise RuntimeError(f"SadTalker not found at {SADTALKER_DIR}")
    preprocess = {"still": "crop", "natural": "full", "expressive": "extcrop"}.get(motion, "full")
    cmd = [
        "python", str(SADTALKER_DIR / "inference.py"),
        "--driven_audio", audio,
        "--source_image", photo,
        "--result_dir", out_dir,
        "--preprocess", preprocess,
        "--checkpoint_dir", str(SADTALKER_DIR / "checkpoints"),
        "--config_path", str(SADTALKER_DIR / "src" / "config" / "facerender.yaml"),
    ]
    if motion == "still":
        cmd.append("--still")
    if enhance:
        cmd += ["--enhancer", "gfpgan"]
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=str(SADTALKER_DIR))
    if result.returncode != 0:
        raise RuntimeError(f"SadTalker failed:\n{result.stderr[-2000:]}")
    for f in sorted(os.listdir(out_dir)):
        if f.endswith(".mp4"):
            return os.path.join(out_dir, f)
    raise FileNotFoundError("SadTalker produced no MP4")


# ── Template service ─────────────────────────────────────────────────────
def _ffmpeg(args: list, out: str) -> str:
    cmd = ["ffmpeg", "-y"] + args + [out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"FFmpeg failed:\n{r.stderr[-2000:]}")
    return out


def _apply_template(video: str, template: str, title: str, out: str) -> str:
    t = title.replace("'", "\\'")
    templates = {
        "minimal_pro": (
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0a0a14,"
            f"drawbox=x=0:y=ih-80:w=iw:h=80:color=0x7c3aed@0.85:t=fill,"
            f"drawtext=text='{t}':fontcolor=white:fontsize=36:x=(w-tw)/2:y=h-56"
        ),
        "social_burst": (
            f"scale=1080:1080:force_original_aspect_ratio=decrease,"
            f"pad=1080:1080:(ow-iw)/2:(oh-ih)/2:color=0x1a0533,"
            f"drawbox=x=0:y=0:w=iw:h=12:color=0xf472b6:t=fill,"
            f"drawbox=x=0:y=ih-12:w=iw:h=12:color=0xf472b6:t=fill,"
            f"drawbox=x=0:y=0:w=12:h=ih:color=0xf472b6:t=fill,"
            f"drawbox=x=iw-12:y=0:w=12:h=ih:color=0xf472b6:t=fill,"
            f"drawtext=text='{t}':fontcolor=white:fontsize=40:x=(w-tw)/2:y=h-70:"
            f"box=1:boxcolor=0xf472b6@0.7:boxborderw=12"
        ),
        "corporate": (
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0xf8fafc,"
            f"drawbox=x=0:y=ih-6:w=iw:h=6:color=0x2563eb:t=fill,"
            f"drawtext=text='{t}':fontcolor=0x1e293b:fontsize=38:x=60:y=h-70"
        ),
        "podcast": (
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0f0f1a,"
            f"drawbox=x=0:y=ih-100:w=iw:h=100:color=0x0f0f1a:t=fill,"
            f"drawtext=text='{t}':fontcolor=0x22d3ee:fontsize=34:x=(w-tw)/2:y=h-72:"
            f"box=1:boxcolor=0x0f0f1a:boxborderw=8"
        ),
        "news_anchor": (
            f"scale=1920:1080:force_original_aspect_ratio=decrease,"
            f"pad=1920:1080:(ow-iw)/2:(oh-ih)/2:color=0x0f172a,"
            f"drawbox=x=0:y=ih-60:w=iw:h=60:color=0xef4444:t=fill,"
            f"drawtext=text='{t} | {t}':fontcolor=white:fontsize=30:"
            f"x=iw-mod(t*300\\,iw+tw):y=h-45"
        ),
    }
    vf = templates.get(template, templates["minimal_pro"])
    return _ffmpeg(["-i", video, "-vf", vf, "-c:a", "copy", "-movflags", "+faststart"], out)


# ── Entry point ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
