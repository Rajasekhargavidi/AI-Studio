import uuid
import os
from pathlib import Path
from fastapi import UploadFile


ALLOWED_IMAGE = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_AUDIO = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}


def new_id() -> str:
    return uuid.uuid4().hex


def save_upload(file: UploadFile, dest_dir: str, allowed_exts: set) -> str:
    """Saves an UploadFile synchronously; returns absolute path."""
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed_exts:
        raise ValueError(f"Unsupported file type {suffix}. Allowed: {allowed_exts}")
    name = f"{new_id()}{suffix}"
    dest = os.path.join(dest_dir, name)
    with open(dest, "wb") as f:
        f.write(file.file.read())
    return dest


async def save_upload_async(file: UploadFile, dest_dir: str, allowed_exts: set) -> str:
    import aiofiles
    suffix = Path(file.filename).suffix.lower()
    if suffix not in allowed_exts:
        raise ValueError(f"Unsupported file type {suffix}. Allowed: {allowed_exts}")
    name = f"{new_id()}{suffix}"
    dest = os.path.join(dest_dir, name)
    async with aiofiles.open(dest, "wb") as f:
        contents = await file.read()
        await f.write(contents)
    return dest
