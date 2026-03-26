"""
TTS Service — ElevenLabs text-to-speech (with fallback to no-TTS)
"""

import os
from typing import Optional, Generator
from loguru import logger

_client = None


def get_tts_client():
    """Get ElevenLabs client (lazy init)"""
    global _client
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        return None
    if _client is None:
        from elevenlabs import ElevenLabs
        _client = ElevenLabs(api_key=api_key)
        logger.info("✅ ElevenLabs TTS initialized")
    return _client


def synthesize_speech(text: str, language: str = "en") -> Optional[bytes]:
    """Convert text to speech audio bytes (MP3).
    
    Uses eleven_multilingual_v2 for Arabic, eleven_monolingual_v1 for English.
    Separate voice IDs can be configured per language.
    """
    client = get_tts_client()
    if client is None:
        return None

    try:
        if language == "ar":
            voice_id = os.getenv("ELEVENLABS_VOICE_ID_AR", os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"))
            model_id = "eleven_multilingual_v2"
        else:
            voice_id = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
            model_id = "eleven_monolingual_v1"

        audio = client.generate(
            text=text,
            voice=voice_id,
            model=model_id,
        )

        # Collect audio chunks
        audio_bytes = b""
        for chunk in audio:
            audio_bytes += chunk

        return audio_bytes if audio_bytes else None

    except Exception as e:
        logger.error(f"TTS error: {e}")
        return None
