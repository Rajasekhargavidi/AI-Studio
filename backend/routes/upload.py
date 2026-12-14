from fastapi import APIRouter, UploadFile, File, HTTPException
from config import settings
from utils.file_utils import save_upload_async, ALLOWED_IMAGE, ALLOWED_AUDIO

router = APIRouter()


@router.post("/photo")
async def upload_photo(file: UploadFile = File(...)):
    """Upload avatar photo (JPG/PNG, max 10 MB)."""
    if file.size and file.size > settings.max_photo_size:
        raise HTTPException(413, "Photo exceeds 10 MB limit")
    try:
        path = await save_upload_async(file, settings.upload_dir, ALLOWED_IMAGE)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"path": path, "filename": file.filename}


@router.post("/voice")
async def upload_voice(file: UploadFile = File(...)):
    """Upload voice sample for cloning (WAV/MP3, max 50 MB, ideally 10–30 s)."""
    if file.size and file.size > settings.max_audio_size:
        raise HTTPException(413, "Audio exceeds 50 MB limit")
    try:
        path = await save_upload_async(file, settings.upload_dir, ALLOWED_AUDIO)
    except ValueError as e:
        raise HTTPException(400, str(e))
    return {"path": path, "filename": file.filename}
