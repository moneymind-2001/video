from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path

from .models import VideoRequest
from .script_writer import create_script
from .video_builder import build_video

app = FastAPI(
    title="Video Studio API",
    description="Backend initial de génération de vidéos verticales.",
    version="0.1.0"
)

@app.get("/health")
def health():
    return {"status": "ok", "service": "video-studio"}

@app.post("/scripts/generate")
def generate_script(request: VideoRequest):
    return create_script(request.topic, request.language, request.duration_seconds)

@app.post("/videos/generate")
def generate_video(request: VideoRequest):
    try:
        script = create_script(request.topic, request.language, request.duration_seconds)
        video_path, audio_path = build_video(script, request.language, request.duration_seconds)
        return {
            "status": "completed",
            "script": script,
            "video_url": f"/videos/{video_path.parent.name}",
            "audio_file": str(audio_path)
        }
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail="FFmpeg est introuvable. Installe FFmpeg et ajoute-le au PATH.") from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Échec de génération : {type(exc).__name__}: {exc}") from exc

@app.get("/videos/{job_id}")
def download_video(job_id: str):
    path = Path("generated") / job_id / "video.mp4"
    if not path.exists():
        # supporte OUTPUT_DIR configuré
        from .config import OUTPUT_DIR
        path = OUTPUT_DIR / job_id / "video.mp4"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Vidéo introuvable")
    return FileResponse(path, media_type="video/mp4", filename="video-studio.mp4")
