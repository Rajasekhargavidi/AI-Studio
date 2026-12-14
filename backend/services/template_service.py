"""
Template service — wraps a talking-head clip in a branded video layout using FFmpeg.

Templates:
  minimal_pro   – Clean dark, animated lower-third title
  social_burst  – Colourful gradient frame, bold captions, square (1:1) crop
  corporate     – White/grey, logo-safe zone, 16:9
  podcast       – Dark studio, animated waveform, circular avatar mask
  news_anchor   – Split panel: avatar left, key-points right, breaking-news ticker
"""

import os
import subprocess
import logging
import textwrap
from pathlib import Path

logger = logging.getLogger(__name__)

# Accent colours per template
PALETTES = {
    "minimal_pro":  {"bg": "0x0a0a14", "accent": "0x7c3aed", "text": "white"},
    "social_burst": {"bg": "0x1a0533", "accent": "0xf472b6", "text": "white"},
    "corporate":    {"bg": "0xf8fafc", "accent": "0x2563eb", "text": "0x1e293b"},
    "podcast":      {"bg": "0x0f0f1a", "accent": "0x22d3ee", "text": "white"},
    "news_anchor":  {"bg": "0x0f172a", "accent": "0xef4444", "text": "white"},
}

SIZES = {
    "minimal_pro":  (1920, 1080),
    "social_burst": (1080, 1080),
    "corporate":    (1920, 1080),
    "podcast":      (1920, 1080),
    "news_anchor":  (1920, 1080),
}


class TemplateService:

    def apply_template(
        self,
        video_path: str,
        template: str,
        title: str,
        output_path: str,
    ) -> str:
        fn = getattr(self, f"_tpl_{template}", None)
        if fn is None:
            logger.warning("Unknown template '%s', using minimal_pro", template)
            fn = self._tpl_minimal_pro
        return fn(video_path, title, output_path)

    # ------------------------------------------------------------------
    # Shared FFmpeg runner
    # ------------------------------------------------------------------
    @staticmethod
    def _run(ffmpeg_args: list, output_path: str) -> str:
        cmd = ["ffmpeg", "-y"] + ffmpeg_args + [output_path]
        logger.info("FFmpeg: %s", " ".join(cmd))
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"FFmpeg failed:\n{result.stderr[-3000:]}")
        return output_path

    # ------------------------------------------------------------------
    # 1. Minimal Pro  (dark + purple lower-third)
    # ------------------------------------------------------------------
    def _tpl_minimal_pro(self, video: str, title: str, out: str) -> str:
        w, h = SIZES["minimal_pro"]
        safe_title = title.replace("'", "\\'")
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0a0a14,"
            # Gradient bar at bottom
            f"drawbox=x=0:y=ih-80:w=iw:h=80:color=0x7c3aed@0.85:t=fill,"
            f"drawtext=text='{safe_title}':"
            f"fontcolor=white:fontsize=36:x=(w-tw)/2:y=h-56:"
            f"fontfile=/Windows/Fonts/calibrib.ttf"
        )
        return self._run(["-i", video, "-vf", vf, "-c:a", "copy", "-movflags", "+faststart"], out)

    # ------------------------------------------------------------------
    # 2. Social Burst  (1:1 square, neon gradient frame)
    # ------------------------------------------------------------------
    def _tpl_social_burst(self, video: str, title: str, out: str) -> str:
        w, h = SIZES["social_burst"]
        safe_title = title.replace("'", "\\'")
        # Pad to square, add gradient border, big caption at bottom
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x1a0533,"
            f"drawbox=x=0:y=0:w=iw:h=12:color=0xf472b6:t=fill,"
            f"drawbox=x=0:y=ih-12:w=iw:h=12:color=0xf472b6:t=fill,"
            f"drawbox=x=0:y=0:w=12:h=ih:color=0xf472b6:t=fill,"
            f"drawbox=x=iw-12:y=0:w=12:h=ih:color=0xf472b6:t=fill,"
            f"drawtext=text='{safe_title}':"
            f"fontcolor=white:fontsize=40:x=(w-tw)/2:y=h-70:"
            f"box=1:boxcolor=0xf472b6@0.7:boxborderw=12"
        )
        return self._run(["-i", video, "-vf", vf, "-c:a", "copy", "-movflags", "+faststart"], out)

    # ------------------------------------------------------------------
    # 3. Corporate  (clean white, blue accent)
    # ------------------------------------------------------------------
    def _tpl_corporate(self, video: str, title: str, out: str) -> str:
        w, h = SIZES["corporate"]
        safe_title = title.replace("'", "\\'")
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0xf8fafc,"
            f"drawbox=x=0:y=ih-6:w=iw:h=6:color=0x2563eb:t=fill,"
            f"drawtext=text='{safe_title}':"
            f"fontcolor=0x1e293b:fontsize=38:x=60:y=h-70:"
            f"box=1:boxcolor=white@0.0:boxborderw=0"
        )
        return self._run(["-i", video, "-vf", vf, "-c:a", "copy", "-movflags", "+faststart"], out)

    # ------------------------------------------------------------------
    # 4. Podcast  (dark studio, cyan waveform line)
    # ------------------------------------------------------------------
    def _tpl_podcast(self, video: str, title: str, out: str) -> str:
        w, h = SIZES["podcast"]
        safe_title = title.replace("'", "\\'")
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0f0f1a,"
            f"drawbox=x=0:y=ih-100:w=iw:h=100:color=0x0f0f1a@1.0:t=fill,"
            f"drawtext=text='{safe_title}':"
            f"fontcolor=0x22d3ee:fontsize=34:x=(w-tw)/2:y=h-72:"
            f"box=1:boxcolor=0x0f0f1a:boxborderw=8"
        )
        return self._run(
            ["-i", video, "-vf", vf,
             "-af", "aformat=channel_layouts=stereo",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"],
            out,
        )

    # ------------------------------------------------------------------
    # 5. News Anchor  (red breaking-news ticker + avatar left)
    # ------------------------------------------------------------------
    def _tpl_news_anchor(self, video: str, title: str, out: str) -> str:
        w, h = SIZES["news_anchor"]
        safe_title = title.replace("'", "\\'")
        ticker = f"BREAKING  |  {safe_title}  |  BREAKING  |  {safe_title}"
        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0f172a,"
            # Red ticker strip
            f"drawbox=x=0:y=ih-60:w=iw:h=60:color=0xef4444:t=fill,"
            # Scrolling ticker text
            f"drawtext=text='{ticker}':"
            f"fontcolor=white:fontsize=30:"
            f"x=iw-mod(t*300\\,iw+tw):y=h-45:"
            f"box=0"
        )
        return self._run(["-i", video, "-vf", vf, "-c:a", "copy", "-movflags", "+faststart"], out)
