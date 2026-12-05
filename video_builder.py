import asyncio
import subprocess
import textwrap
import uuid
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

from .config import OUTPUT_DIR

VOICE = {
    "fr": "fr-FR-HenriNeural",
    "ht": "fr-FR-HenriNeural",  # voix de secours : le créole peut nécessiter un fournisseur spécialisé
    "pt-BR": "pt-BR-AntonioNeural",
    "en": "en-US-GuyNeural",
    "es": "es-ES-AlvaroNeural",
}

def _font(size: int):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except Exception:
            continue
    return ImageFont.load_default()

def _make_card(path: Path, title: str, body: str, index: int):
    # Cartes graphiques générées localement : ce ne sont pas des photos IA.
    image = Image.new("RGB", (1080, 1920), (18 + (index * 13) % 45, 28, 55 + (index * 17) % 65))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((70, 250, 1010, 1660), radius=45, outline=(230, 230, 245), width=4)
    draw.text((110, 360), f"VIDEO STUDIO  •  {index+1}", font=_font(34), fill="white")
    y = 620
    for line in textwrap.wrap(title, width=23):
        draw.text((110, y), line, font=_font(66), fill="white")
        y += 90
    y += 70
    for line in textwrap.wrap(body, width=27):
        draw.text((110, y), line, font=_font(42), fill=(220, 230, 245))
        y += 65
    image.save(path, quality=92)

async def _make_audio(text: str, language: str, path: Path):
    voice = VOICE.get(language, VOICE["fr"])
    communicate = edge_tts.Communicate(text=text, voice=voice)
    await communicate.save(str(path))

def build_video(script: dict, language: str, duration_seconds: int):
    job_id = uuid.uuid4().hex[:12]
    job_dir = OUTPUT_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    scenes = script.get("scenes") or []
    narration = " ".join(str(s.get("narration", "")) for s in scenes).strip()
    if not narration:
        narration = str(script.get("hook", script.get("title", "Video Studio")))

    audio_path = job_dir / "voice.mp3"
    asyncio.run(_make_audio(narration, language, audio_path))

    # Répartit la durée demandée entre les cartes.
    scene_count = max(1, len(scenes))
    seconds_per_scene = duration_seconds / scene_count
    concat_file = job_dir / "clips.txt"
    clip_paths = []
    for i, scene in enumerate(scenes):
        card = job_dir / f"scene_{i:02d}.png"
        clip = job_dir / f"scene_{i:02d}.mp4"
        _make_card(card, str(script.get("title", "Video Studio")), str(scene.get("visual", scene.get("narration", ""))), i)
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(card),
            "-t", f"{seconds_per_scene:.3f}", "-vf",
            "scale=1080:1920,format=yuv420p,fps=30",
            "-an", "-c:v", "libx264", str(clip)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clip_paths.append(clip)

    with concat_file.open("w", encoding="utf-8") as f:
        for clip in clip_paths:
            f.write(f"file '{clip.as_posix()}'\n")

    silent_video = job_dir / "silent.mp4"
    output_video = job_dir / "video.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c", "copy", str(silent_video)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", str(silent_video), "-i", str(audio_path),
        "-map", "0:v:0", "-map", "1:a:0", "-shortest",
        "-c:v", "libx264", "-c:a", "aac", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(output_video)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return output_video, audio_path
