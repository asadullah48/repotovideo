"""
🎤 Viral Video TTS — Qwen TTS

Generates voiceover audio for each scene using Qwen's TTS capabilities.
Uses Edge TTS as the backend (free, no API key required).

Note: Qwen itself doesn't have a direct TTS API, so we use Edge TTS
which provides high-quality neural voices for free.
"""

import os
import asyncio
import subprocess
from pathlib import Path

import edge_tts
from loguru import logger


# Default voice for Qwen TTS (using Edge TTS backend)
# More voices available: edge-tts --list-voices
VOICE = "en-US-ChristopherNeural"  # Clear, professional male voice
VOICE_ALTERNATIVE = "en-US-JennyNeural"  # Warm female voice

MODEL = "edge-tts"  # Using Edge TTS as backend

TONE_HINTS = {
    "hook": "Say this with excitement and energy, like revealing something amazing. Grab attention immediately:",
    "what": "Say this with confidence and authority, introducing something impressive:",
    "features": "Say this with building excitement, each item more impressive than the last:",
    "tech": "Say this like listing an impressive roster, with emphasis on each name:",
    "stats": "Say this with pride, emphasizing the numbers like they're incredible achievements:",
    "cta": "Say this as a powerful, memorable call to action. End strong:",
}


class TTSError(Exception):
    """Custom exception for TTS-related errors."""
    pass


# Voice presets for different moods
VOICE_PRESETS = {
    "energetic": "en-US-ChristopherNeural",
    "warm": "en-US-JennyNeural",
    "confident": "en-US-GuyNeural",
    "deep": "en-US-EricNeural",
    "friendly": "en-US-MichelleNeural",
}


def get_voice_for_preset(preset: str) -> str:
    """Get voice name from preset."""
    return VOICE_PRESETS.get(preset.lower(), VOICE)


async def generate_audio_edge_tts(
    text: str,
    output_path: str,
    voice: str = VOICE,
    rate: str = "+0%",
    volume: str = "+0%",
    pitch: str = "+0Hz",
) -> float:
    """Generate audio using Edge TTS.
    
    Returns:
        Duration in seconds
    """
    communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume, pitch=pitch)
    
    # Generate audio to temporary WAV file
    temp_wav = output_path.replace(".mp3", "_temp.wav")
    await communicate.save(temp_wav)
    
    # Convert to MP3 with proper bitrate
    ffmpeg_result = subprocess.run(
        ["ffmpeg", "-y", "-i", temp_wav, "-b:a", "192k", output_path],
        capture_output=True, text=True,
    )
    
    # Cleanup temp file
    try:
        os.remove(temp_wav)
    except OSError:
        pass
    
    if ffmpeg_result.returncode != 0:
        raise TTSError(f"FFmpeg conversion failed: {ffmpeg_result.stderr}")
    
    # Get duration
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
             "-of", "csv=p=0", output_path],
            capture_output=True, text=True,
        )
        return float(result.stdout.strip())
    except (ValueError, AttributeError):
        logger.warning(f"Could not read duration, using estimate")
        return max(len(text.split()) * 0.35, 3.0)


def generate_voiceover(
    voiceover_scripts: dict[str, str],
    output_dir: str,
    voice: str = VOICE,
) -> dict[str, float]:
    """Generate TTS audio for each scene using Edge TTS.
    
    Args:
        voiceover_scripts: Dict of scene_id -> script text
        output_dir: Directory to save audio files
        voice: Voice preset or specific voice name
        
    Returns:
        dict of scene_id -> duration in seconds
    
    Raises:
        TTSError: If TTS generation or audio conversion fails
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    if not voiceover_scripts:
        raise TTSError("No voiceover scripts provided")

    # Resolve voice preset to actual voice name
    if voice in VOICE_PRESETS:
        actual_voice = VOICE_PRESETS[voice]
    else:
        actual_voice = voice

    durations = {}
    scene_index = 0

    for scene_id, script in voiceover_scripts.items():
        if not script or not script.strip():
            logger.warning(f"Empty script for scene '{scene_id}', skipping")
            continue
            
        fname = f"scene_{scene_index:02d}.mp3"
        mp3_path = str(out / fname)

        tone = TONE_HINTS.get(scene_id, "Say this naturally and engagingly:")
        # For Edge TTS, we don't include tone hints in the text
        # The voice itself conveys the tone
        prompt = script.strip()

        logger.info(f"Generating TTS for scene '{scene_id}' ({fname}) with voice {actual_voice}...")

        try:
            # Run async function in sync context
            dur = asyncio.run(generate_audio_edge_tts(prompt, mp3_path, voice=actual_voice))
        except Exception as e:
            logger.error(f"TTS generation failed for scene '{scene_id}': {e}")
            raise TTSError(f"TTS generation failed for scene '{scene_id}': {e}")

        durations[scene_id] = dur
        logger.info(f"  ✅ {scene_id}: {dur:.2f}s")

        scene_index += 1

    if not durations:
        raise TTSError("No audio files were generated")

    return durations


if __name__ == "__main__":
    import json
    import sys

    if len(sys.argv) < 2:
        print("Usage: python qwen_tts.py <analysis.json> [output_dir] [voice]")
        sys.exit(1)

    with open(sys.argv[1]) as f:
        analysis = json.load(f)

    out_dir = sys.argv[2] if len(sys.argv) > 2 else "./audio_viral"
    voice = sys.argv[3] if len(sys.argv) > 3 else VOICE
    
    durations = generate_voiceover(analysis["voiceover_scripts"], out_dir, voice=voice)
    print(json.dumps(durations, indent=2))
