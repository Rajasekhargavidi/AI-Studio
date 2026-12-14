from pydantic_settings import BaseSettings
from pathlib import Path
import os

BASE_DIR = Path(__file__).parent


class Settings(BaseSettings):
    # Paths
    upload_dir: str = str(BASE_DIR / "uploads")
    output_dir: str = str(BASE_DIR / "outputs")
    temp_dir: str = str(BASE_DIR / "temp")
    models_dir: str = str(BASE_DIR.parent / "models")

    # SadTalker path
    sadtalker_path: str = str(BASE_DIR.parent / "models" / "SadTalker")

    # Voice backend: "xtts" | "f5tts" | "mock"
    voice_backend: str = "xtts"

    # CORS
    frontend_url: str = "http://localhost:3000"

    # Max upload sizes (bytes)
    max_photo_size: int = 10 * 1024 * 1024   # 10 MB
    max_audio_size: int = 50 * 1024 * 1024   # 50 MB

    class Config:
        env_file = ".env"


settings = Settings()

# Ensure directories exist
for d in [settings.upload_dir, settings.output_dir, settings.temp_dir]:
    os.makedirs(d, exist_ok=True)
