from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from routes import upload, generate, jobs

app = FastAPI(
    title="AI Avatar Studio",
    version="1.0.0",
    description="Local HeyGen alternative — photo + voice → natural lipsync video",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve generated files
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")
app.mount("/outputs", StaticFiles(directory=settings.output_dir), name="outputs")

app.include_router(upload.router,   prefix="/api/upload",   tags=["Upload"])
app.include_router(generate.router, prefix="/api/generate", tags=["Generate"])
app.include_router(jobs.router,     prefix="/api/jobs",     tags=["Jobs"])


@app.get("/health")
async def health():
    import shutil, os
    return {
        "status": "ok",
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "sadtalker": os.path.exists(settings.sadtalker_path),
    }
