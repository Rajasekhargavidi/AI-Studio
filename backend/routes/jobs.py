from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from services.pipeline import job_store
import os

router = APIRouter()


@router.get("/{job_id}")
async def get_job(job_id: str):
    """Poll job status."""
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    return job


@router.get("/{job_id}/download")
async def download_video(job_id: str):
    """Download the finished video."""
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if job["status"] != "done":
        raise HTTPException(400, f"Job is not finished yet (status={job['status']})")
    path = job.get("output_path")
    if not path or not os.path.exists(path):
        raise HTTPException(404, "Output file not found")
    return FileResponse(path, media_type="video/mp4", filename=os.path.basename(path))


@router.get("/")
async def list_jobs():
    """List all jobs (for the history panel)."""
    return [{"id": k, **v} for k, v in job_store.items()]
