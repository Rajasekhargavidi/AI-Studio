"""
Main pipeline — wires voice → lipsync → template → final MP4.
Runs in a background thread (FastAPI BackgroundTasks).
"""

import os
import time
import traceback
import logging
from pathlib import Path

from config import settings
from services.voice_service import VoiceService
from services.lipsync_service import LipsyncService
from services.template_service import TemplateService
from utils.file_utils import new_id

logger = logging.getLogger(__name__)

# In-memory job store (fine for local single-node use)
job_store: dict = {}

_voice_svc = VoiceService()
_lipsync_svc = LipsyncService()
_template_svc = TemplateService()


def _update(job_id: str, **kwargs):
    job_store[job_id].update(kwargs)


def run_pipeline(job_id: str, req: dict):
    """Synchronous pipeline — called from a background thread."""
    try:
        _update(job_id, status="running", progress=5, stage="Starting pipeline…")

        photo_path  = req["photo_path"]
        voice_path  = req["voice_path"]
        script      = req["script"]
        template    = req.get("template", "minimal_pro")
        title       = req.get("title", "")
        enhance     = req.get("enhance_face", True)
        motion      = req.get("head_motion", "natural")

        run_dir = os.path.join(settings.temp_dir, job_id)
        os.makedirs(run_dir, exist_ok=True)

        # ── Step 1 · Voice synthesis ────────────────────────────────
        _update(job_id, progress=15, stage="Cloning voice and synthesising speech…")
        speech_path = os.path.join(run_dir, "speech.wav")
        _voice_svc.clone_and_speak(voice_path, script, speech_path)
        _update(job_id, progress=35, stage="Voice synthesis complete ✓")

        # ── Step 2 · Lipsync (SadTalker) ────────────────────────────
        _update(job_id, progress=40, stage="Generating talking head with lipsync…")
        sadtalker_out = os.path.join(run_dir, "sadtalker_out")
        os.makedirs(sadtalker_out, exist_ok=True)
        raw_video = _lipsync_svc.generate_talking_head(
            photo_path=photo_path,
            audio_path=speech_path,
            output_dir=sadtalker_out,
            head_motion=motion,
            enhance_face=enhance,
        )
        _update(job_id, progress=80, stage="Lipsync complete ✓")

        # ── Step 3 · Template overlay ────────────────────────────────
        _update(job_id, progress=85, stage=f"Applying '{template}' template…")
        final_name = f"avatar_{job_id}.mp4"
        final_path = os.path.join(settings.output_dir, final_name)
        _template_svc.apply_template(
            video_path=raw_video,
            template=template,
            title=title,
            output_path=final_path,
        )
        _update(job_id, progress=100, stage="Done ✓",
                status="done", output_path=final_path,
                finished_at=time.time())

    except Exception as exc:
        logger.error("Pipeline error for job %s: %s", job_id, exc)
        logger.debug(traceback.format_exc())
        _update(job_id, status="error", stage=f"Error: {exc}", error=str(exc))
