"""
🎬 RepoToViralVideo API Server

FastAPI server that handles the full pipeline:
POST /api/generate → analyze repo → TTS → render → return video
"""

import asyncio
import os
import re
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, field_validator
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from loguru import logger
from dotenv import load_dotenv

from pipeline.viral_analyzer import analyze_repo_for_viral as gemini_analyze
from pipeline.viral_tts import generate_voiceover as gemini_tts, TTSError as GeminiTTSError
from pipeline.qwen_analyzer import analyze_repo_for_viral as qwen_analyze
from pipeline.qwen_tts import generate_voiceover as qwen_tts, TTSError as QwenTTSError
from pipeline.claude_analyzer import analyze_repo_for_viral as claude_analyze
from pipeline.viral_renderer import generate_composition, render_video, VIDEO_DIR, RenderError

# Load environment variables
load_dotenv()

# Configure logging
logger.remove()
logger.add(
    "logs/api.log",
    rotation="10 MB",
    retention="7 days",
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
)
logger.add(
    lambda msg: print(msg, end=""),
    level="INFO",
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>"
)

# Rate limiter setup
limiter = Limiter(key_func=get_remote_address)
RATE_LIMIT = os.getenv("RATE_LIMIT_PER_MINUTE", "10")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting RepoToViralVideo API server...")
    # Ensure logs directory exists
    Path("logs").mkdir(exist_ok=True)
    yield
    logger.info("Shutting down API server...")
    # Cleanup old job files on shutdown
    _cleanup_all_jobs()

app = FastAPI(
    title="RepoToViralVideo API",
    description="Generate viral promo videos from GitHub repositories",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Track active jobs (with timestamps for cleanup)
jobs: dict[str, dict] = {}
JOB_TTL_SECONDS = int(os.getenv("JOB_TTL_SECONDS", "3600"))


def _cleanup_old_jobs():
    """Remove jobs older than JOB_TTL_SECONDS."""
    now = time.time()
    expired = [jid for jid, j in jobs.items() if now - j.get("created_at", now) > JOB_TTL_SECONDS]
    for jid in expired:
        jobs.pop(jid, None)
    if expired:
        logger.info(f"Cleaned up {len(expired)} expired jobs")


def _cleanup_all_jobs():
    """Clean up all job data on shutdown."""
    jobs.clear()
    logger.info("Cleared all job records")


GITHUB_URL_RE = re.compile(r"^https?://(www\.)?github\.com/[\w.\-]+/[\w.\-]+/?$")


class GenerateRequest(BaseModel):
    repo_url: str
    api_key: str | None = None  # Optional if using env var
    ai_provider: str = "gemini"  # "gemini", "qwen", or "claude"
    music: str = "tech"
    voice: str = "Puck"
    music_volume: float = 0.22

    @field_validator("repo_url")
    @classmethod
    def validate_repo_url(cls, v: str) -> str:
        v = v.strip().rstrip("/")
        if not GITHUB_URL_RE.match(v + "/"):
            raise ValueError(
                f"Invalid GitHub URL: '{v}'. Expected format: https://github.com/owner/repo"
            )
        return v

    @field_validator("ai_provider")
    @classmethod
    def validate_ai_provider(cls, v: str) -> str:
        if v not in ("gemini", "qwen", "claude"):
            raise ValueError(f"Invalid AI provider: '{v}'. Must be 'gemini', 'qwen', or 'claude'")
        return v

    @field_validator("voice")
    @classmethod
    def validate_voice(cls, v: str) -> str:
        # Allow voices for all providers
        valid_voices = {"Puck", "Kore", "Aoede", "Charon",  # Gemini
                        "energetic", "warm", "confident", "deep", "friendly"}  # Qwen/Claude
        if v not in valid_voices:
            raise ValueError(f"Invalid voice: '{v}'. Must be one of {valid_voices}")
        return v


class JobStatus(BaseModel):
    job_id: str
    status: str  # "pending" | "analyzing" | "voiceover" | "rendering" | "done" | "error"
    step: int  # 1-3
    message: str
    video_path: str | None = None


@app.post("/api/generate")
@limiter.limit(f"{RATE_LIMIT}/minute")
async def generate_video(request: Request, req: GenerateRequest) -> dict:
    """Start a video generation job. Returns job_id to poll for status."""
    _cleanup_old_jobs()
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {
        "status": "pending", "step": 0, "message": "Starting...",
        "video_path": None, "created_at": time.time(),
    }
    
    logger.info(f"New job {job_id}: {req.repo_url} (music={req.music}, voice={req.voice})")

    # Run pipeline in background
    asyncio.create_task(_run_pipeline(job_id, req))

    return {"job_id": job_id}


@app.get("/api/status/{job_id}")
@limiter.limit("30/minute")
async def get_status(request: Request, job_id: str) -> JobStatus:
    """Poll job status."""
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    return JobStatus(job_id=job_id, **jobs[job_id])


@app.get("/api/download/{job_id}")
@limiter.limit("10/minute")
async def download_video(request: Request, job_id: str):
    """Download the rendered video."""
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")

    job = jobs[job_id]
    if job["status"] != "done" or not job["video_path"]:
        raise HTTPException(400, "Video not ready")

    path = job["video_path"]
    if not os.path.exists(path):
        raise HTTPException(404, "Video file not found")

    logger.info(f"Download requested for job {job_id}: {path}")
    return FileResponse(
        path,
        media_type="video/mp4",
        filename=os.path.basename(path),
    )


MUSIC_MAP = {
    "chill": "music/chill.mp3",
    "upbeat": "music/upbeat.mp3",
    "tech": "music/tech.mp3",
    "hype": "music/hype.mp3",
}


async def _run_pipeline(job_id: str, req: GenerateRequest):
    """Run the full video generation pipeline."""
    try:
        # Set API key for the selected provider
        if req.api_key:
            if req.ai_provider == "gemini":
                os.environ["GEMINI_API_KEY"] = req.api_key
            elif req.ai_provider == "qwen":
                os.environ["DASHSCOPE_API_KEY"] = req.api_key
            else:  # claude
                os.environ["ANTHROPIC_API_KEY"] = req.api_key

        # Select analyzer and TTS based on provider
        if req.ai_provider == "gemini":
            analyzer = gemini_analyze
            tts_func = gemini_tts
            logger.info(f"Job {job_id}: Using Gemini for analysis and TTS")
        elif req.ai_provider == "qwen":
            analyzer = qwen_analyze
            tts_func = qwen_tts
            logger.info(f"Job {job_id}: Using Qwen for analysis and Edge TTS for voiceover")
        else:  # claude
            analyzer = claude_analyze
            tts_func = qwen_tts  # Use Edge TTS for Claude (free)
            logger.info(f"Job {job_id}: Using Claude for analysis and Edge TTS for voiceover")

        # Step 1: AI Analysis
        jobs[job_id] = {"status": "analyzing", "step": 1, "message": f"Analyzing repo with {req.ai_provider.title()}...", "video_path": None}
        logger.info(f"Job {job_id}: Step 1/3 - Analyzing repo...")
        analysis = await analyzer(req.repo_url)
        analysis_dict = asdict(analysis)

        # Step 2: Generate voiceover
        jobs[job_id] = {"status": "voiceover", "step": 2, "message": "Generating voiceover...", "video_path": None}
        logger.info(f"Job {job_id}: Step 2/3 - Generating voiceover...")
        audio_dir = str(VIDEO_DIR / "public" / "audio_viral")
        
        # Map voice preset for non-Gemini providers
        voice = req.voice
        if req.ai_provider != "gemini" and req.voice in {"Puck", "Kore", "Aoede", "Charon"}:
            # Map Gemini voices to Edge TTS equivalents
            voice_map = {"Puck": "energetic", "Kore": "confident", "Aoede": "warm", "Charon": "deep"}
            voice = voice_map.get(req.voice, "energetic")
        
        durations = await asyncio.to_thread(
            tts_func, analysis.voiceover_scripts, audio_dir, voice=voice
        )

        # Step 3: Render video
        jobs[job_id] = {"status": "rendering", "step": 3, "message": "Rendering video...", "video_path": None}
        logger.info(f"Job {job_id}: Step 3/3 - Rendering video...")
        music_track = MUSIC_MAP.get(req.music, "music/tech.mp3")
        generate_composition(analysis_dict, durations, music_track=music_track, music_volume=req.music_volume)

        repo_name = req.repo_url.rstrip("/").split("/")[-1]
        output_name = f"viral-{repo_name}-{job_id}.mp4"
        output_path = await asyncio.to_thread(render_video, output_name)

        # Done
        jobs[job_id] = {
            "status": "done",
            "step": 3,
            "message": f"Video ready! (Powered by {req.ai_provider.title()})",
            "video_path": output_path,
        }
        
        logger.info(f"Job {job_id} completed successfully: {output_path}")

    except (GeminiTTSError, QwenTTSError) as e:
        logger.error(f"Job {job_id} TTS error: {e}")
        jobs[job_id] = {
            "status": "error",
            "step": jobs[job_id].get("step", 0),
            "message": f"Voiceover generation failed: {e}",
            "video_path": None,
        }
    except RenderError as e:
        logger.error(f"Job {job_id} render error: {e}")
        jobs[job_id] = {
            "status": "error",
            "step": jobs[job_id].get("step", 0),
            "message": f"Video rendering failed: {e}",
            "video_path": None,
        }
    except Exception as e:
        logger.exception(f"Job {job_id} unexpected error: {e}")
        jobs[job_id] = {
            "status": "error",
            "step": jobs[job_id].get("step", 0),
            "message": f"Unexpected error: {e}",
            "video_path": None,
        }


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    logger.info(f"Server starting on {host}:{port}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level=None,  # Let loguru handle all logging
    )
