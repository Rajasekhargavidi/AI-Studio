"""
setup_models.py — download and prepare all required model weights.

Usage:
    python scripts/setup_models.py

What it does:
1. Clones SadTalker into models/SadTalker
2. Downloads SadTalker checkpoints (~700 MB)
3. Optionally installs XTTS-v2 weights via the TTS library
"""

import os, sys, subprocess, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
MODELS_DIR = ROOT / "models"
MODELS_DIR.mkdir(exist_ok=True)


def run(cmd, **kwargs):
    print(f"\n▶ {' '.join(cmd)}")
    subprocess.run(cmd, check=True, **kwargs)


def clone_sadtalker():
    dest = MODELS_DIR / "SadTalker"
    if dest.exists():
        print("✓ SadTalker already cloned — skipping.")
        return
    run(["git", "clone", "--depth", "1",
         "https://github.com/OpenTalker/SadTalker.git", str(dest)])
    run([sys.executable, "-m", "pip", "install", "-r",
         str(dest / "requirements.txt")])


def download_sadtalker_checkpoints():
    dest = MODELS_DIR / "SadTalker" / "checkpoints"
    dest.mkdir(exist_ok=True)
    if any(dest.iterdir()):
        print("✓ SadTalker checkpoints already present — skipping.")
        return

    # Official release checkpoint script
    script = MODELS_DIR / "SadTalker" / "scripts" / "download_models.sh"
    if script.exists():
        print("⬇ Running SadTalker download script…")
        subprocess.run(["bash", str(script)], cwd=str(MODELS_DIR / "SadTalker"), check=True)
    else:
        print("⚠ Could not find download_models.sh — download checkpoints manually from")
        print("  https://github.com/OpenTalker/SadTalker/releases")
        print(f"  and place them in:  {dest}")


def install_tts():
    try:
        import TTS  # noqa
        print("✓ Coqui TTS already installed.")
    except ImportError:
        print("⬇ Installing Coqui TTS (XTTS-v2)…")
        run([sys.executable, "-m", "pip", "install", "TTS"])
        print("  First use will download ~2 GB of XTTS-v2 weights automatically.")


def check_ffmpeg():
    import shutil
    if shutil.which("ffmpeg"):
        print("✓ FFmpeg found.")
    else:
        print("⚠ FFmpeg not found. Install it from https://ffmpeg.org/download.html")
        print("  Windows: winget install ffmpeg")


if __name__ == "__main__":
    print("=" * 60)
    print(" AI Avatar Studio — Model Setup")
    print("=" * 60)
    check_ffmpeg()
    clone_sadtalker()
    download_sadtalker_checkpoints()
    install_tts()
    print("\n✅ Setup complete! Run the app with:")
    print("   Backend : cd backend && uvicorn main:app --reload")
    print("   Frontend: cd frontend && npm install && npm run dev")
