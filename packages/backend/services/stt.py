"""
STT Service — Faster Whisper speech-to-text
"""

import io
import numpy as np
from loguru import logger

_model = None


def get_whisper_model():
    """Lazy-load Whisper model"""
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        logger.info("🎤 Loading Whisper model (base)...")
        _model = WhisperModel("base", device="cpu", compute_type="float32")
        logger.info("✅ Whisper model loaded")
    return _model


def transcribe_audio(audio_bytes: bytes, language: str = None) -> str:
    """Transcribe audio bytes to text.
    
    Accepts any audio format supported by PyAV (webm/opus, wav, mp3, etc.).
    faster-whisper's transcribe() decodes via PyAV when given a BinaryIO stream.
    Falls back to raw float32 PCM if BinaryIO decode fails.
    
    Args:
        audio_bytes: Raw audio data
        language: "en", "ar", or None for auto-detect. Whisper supports Arabic natively.
    """
    try:
        if len(audio_bytes) < 100:  # Too short to contain anything
            return ""

        model = get_whisper_model()

        # Map our language codes to Whisper language codes
        whisper_lang = None
        if language == "ar":
            whisper_lang = "ar"
        elif language == "en":
            whisper_lang = "en"
        # else: None = auto-detect

        # Try as encoded audio stream first (webm/opus from browser MediaRecorder)
        audio_stream = io.BytesIO(audio_bytes)
        segments, info = model.transcribe(
            audio_stream,
            beam_size=3,
            language=whisper_lang,
            vad_filter=True,
            vad_parameters={"min_silence_duration_ms": 500},
        )

        text = " ".join(seg.text.strip() for seg in segments)
        logger.info(f"🎤 Transcribed ({info.language}, {info.duration:.1f}s): {text[:100]}")
        return text.strip()

    except Exception as e:
        logger.error(f"Transcription error: {e}")
        # Fallback: try as raw float32 PCM
        try:
            audio_array = np.frombuffer(audio_bytes, dtype=np.float32)
            if len(audio_array) < 1600:
                return ""
            segments, info = model.transcribe(
                audio_array,
                beam_size=3,
                language=whisper_lang,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 500},
            )
            text = " ".join(seg.text.strip() for seg in segments)
            return text.strip()
        except Exception as e2:
            logger.error(f"Fallback transcription also failed: {e2}")
            return ""
