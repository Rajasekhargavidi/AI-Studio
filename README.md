# AI Avatar Studio 🎬

> Local HeyGen alternative — your photo + your voice + a script = natural lip-synced video.  
> Runs 100 % on your machine. No API fees. No cloud data transfer.

---

## What it does

| Step | Technology | What you get |
|------|-----------|--------------|
| **Voice cloning** | Coqui XTTS-v2 / F5-TTS | Your voice speaks any script |
| **Lipsync** | SadTalker | Natural 3-D facial motion, eye blinks, head pose |
| **Template** | FFmpeg | 5 modern layouts for social media & corporate use |
| **UI** | Next.js 14 + Tailwind | Beautiful dark-theme studio |

---

## Requirements

| | Minimum | Recommended |
|---|---|---|
| **GPU** | NVIDIA 8 GB VRAM | RTX 3090 / 4090 (24 GB) |
| **RAM** | 16 GB | 32 GB |
| **Python** | 3.10 | 3.11 |
| **Node.js** | 18 | 20 |
| **CUDA** | 11.8 | 12.x |
| **FFmpeg** | any | latest |

> ⚠️ No NVIDIA GPU? Set `VOICE_BACKEND=mock` to run without voice cloning (silent clip, for UI testing only).

---

## Quick Start (Windows)

```bat
# 1. Clone or download this project
cd C:\Users\you\Studio

# 2. Run the setup script (installs deps + downloads models)
scripts\setup.bat

# 3. Terminal A — start backend
cd backend
uvicorn main:app --reload

# 4. Terminal B — start frontend
cd frontend
npm run dev

# 5. Open browser
start http://localhost:3000
```

---

## Manual Setup

### Backend

```powershell
cd backend
pip install -r requirements.txt

# Copy and edit environment
copy ..\\.env.example .env
```

### Models

```powershell
# 1. SadTalker (lipsync engine — ~700 MB checkpoints)
cd models
git clone --depth 1 https://github.com/OpenTalker/SadTalker.git
cd SadTalker
pip install -r requirements.txt
bash scripts/download_models.sh      # or download_models.bat on Windows

# 2. Voice cloning — choose ONE:
#    Option A: XTTS-v2 (non-commercial, great quality)
pip install TTS

#    Option B: F5-TTS (MIT license — better for promotional use)
pip install f5-tts
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

---

## Templates

| Name | Aspect | Best for |
|------|--------|---------|
| **Minimal Pro** | 16:9 | LinkedIn, corporate reels |
| **Social Burst** | 1:1 | Instagram, TikTok |
| **Corporate** | 16:9 | Presentations, reports |
| **Podcast Studio** | 16:9 | Thought-leadership clips |
| **News Anchor** | 16:9 | Announcements, breaking news |

---

## Configuration (backend/.env)

```env
# Voice backend: "xtts" | "f5tts" | "mock"
VOICE_BACKEND=xtts

# Head motion: "still" | "natural" | "expressive"
# (passed per-request via the UI)

# Override model paths if needed
# SADTALKER_PATH=D:/models/SadTalker
```

---

## Photo Tips (for best lipsync)

- ✅ Front-facing, eyes visible
- ✅ Good even lighting (no harsh shadows on face)
- ✅ Plain or blurred background
- ✅ 512 × 512 px or larger
- ❌ Sunglasses, face masks
- ❌ Extreme side angle

## Voice Sample Tips

- ✅ 10–30 seconds of **your natural speaking voice**
- ✅ No background music or noise
- ✅ WAV 44.1 kHz / 16-bit (MP3 also works)
- ❌ Whisper, shout, or singing clips

---

## License Notices

| Component | License | Commercial use |
|-----------|---------|----------------|
| SadTalker | CC BY-NC 4.0 | **Non-commercial only** — verify before distributing promotional videos |
| Coqui XTTS-v2 | Coqui Public Model License | **Non-commercial** |
| F5-TTS model weights | CC BY-NC 4.0 | **Non-commercial** (check repo for updates) |
| This app code | MIT | ✅ Free for any use |

> **Important for Deloitte / corporate use:** AI-generated avatar videos may require legal review, AI content labelling, and compliance with Deloitte's internal AI usage policy before being shared on social media. Consult your legal and comms teams before distributing.

---

## Architecture

```
Browser (Next.js)
    │  Upload photo + voice
    │  POST /api/generate
    ▼
FastAPI (Python)
    │  Background job
    ▼
Pipeline:
  1. VoiceService   → XTTS-v2 / F5-TTS → speech.wav
  2. LipsyncService → SadTalker         → talking_head.mp4
  3. TemplateService → FFmpeg            → final_video.mp4
    │
    ▼
Poll /api/jobs/{id}  → 0–100 % progress
Download /api/jobs/{id}/download
```
