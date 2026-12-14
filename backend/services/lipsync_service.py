"""
Lipsync service — drives SadTalker to produce a natural talking-head video.

SadTalker (https://github.com/OpenTalker/SadTalker):
  - Input : single photo  +  audio WAV
  - Output: MP4 with realistic 3-D facial motion + eye blinks + head pose
  - GPU   : ~6 GB VRAM (256-frame default)

Install:
  cd models
  git clone https://github.com/OpenTalker/SadTalker
  cd SadTalker && pip install -r requirements.txt
  python scripts/download_models.sh   # or download_models.bat on Windows
"""

import os
import subprocess
import logging
from pathlib import Path
from config import settings

logger = logging.getLogger(__name__)


class LipsyncService:

    def generate_talking_head(
        self,
        photo_path: str,
        audio_path: str,
        output_dir: str,
        head_motion: str = "natural",   # "still" | "natural" | "expressive"
        enhance_face: bool = True,
    ) -> str:
        """
        Run SadTalker and return path to the output MP4.
        """
        sadtalker_dir = settings.sadtalker_path
        if not os.path.exists(sadtalker_dir):
            raise RuntimeError(
                f"SadTalker not found at {sadtalker_dir}. "
                "Run: cd models && git clone https://github.com/OpenTalker/SadTalker"
            )

        preprocess_map = {
            "still": "crop",
            "natural": "full",          # detects body region → more natural framing
            "expressive": "extcrop",
        }
        preprocess = preprocess_map.get(head_motion, "full")

        cmd = [
            "python", os.path.join(sadtalker_dir, "inference.py"),
            "--driven_audio",   audio_path,
            "--source_image",   photo_path,
            "--result_dir",     output_dir,
            "--preprocess",     preprocess,
            "--checkpoint_dir", os.path.join(sadtalker_dir, "checkpoints"),
            "--config_path",    os.path.join(sadtalker_dir, "src", "config",
                                             "facerender.yaml"),
        ]

        if head_motion == "still":
            cmd.append("--still")                    # minimal head sway
        if enhance_face:
            cmd += ["--enhancer", "gfpgan"]          # GFPGAN face restoration

        logger.info("SadTalker command: %s", " ".join(cmd))
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=sadtalker_dir)
        if result.returncode != 0:
            raise RuntimeError(f"SadTalker failed:\n{result.stderr[-2000:]}")

        # SadTalker writes the mp4 into output_dir
        for fname in sorted(os.listdir(output_dir)):
            if fname.endswith(".mp4"):
                return os.path.join(output_dir, fname)

        raise FileNotFoundError(f"SadTalker produced no MP4 in {output_dir}")
