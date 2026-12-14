from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from services.pipeline import run_pipeline, job_store
from utils.file_utils import new_id
import time

router = APIRouter()


class GenerateRequest(BaseModel):
    photo_path: str
    voice_path: str
    script: str
    template: str = "minimal_pro"
    title: str = ""
    # Optional settings
    enhance_face: bool = True
    head_motion: str = "natural"  # "natural" | "still" | "expressive"
    output_format: str = "mp4"    # mp4 | webm


@router.post("/")
async def generate_video(req: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Start video generation pipeline.
    Returns a job_id — poll /api/jobs/{job_id} for progress.
    """
    import os
    for label, path in [("photo", req.photo_path), ("voice", req.voice_path)]:
        if not os.path.exists(path):
            raise HTTPException(400, f"{label} file not found: {path}")
    if not req.script.strip():
        raise HTTPException(400, "Script must not be empty")

    job_id = new_id()
    job_store[job_id] = {
        "id": job_id,
        "status": "queued",
        "progress": 0,
        "stage": "Waiting…",
        "created_at": time.time(),
        "output_path": None,
        "error": None,
    }

    background_tasks.add_task(run_pipeline, job_id, req.dict())
    return {"job_id": job_id}
