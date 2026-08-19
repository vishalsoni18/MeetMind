"""
Transcription service — wraps Speech-to-Text using Groq (free tier) or OpenAI Whisper.
"""

from __future__ import annotations

import os
import logging
from pathlib import Path

from openai import AsyncOpenAI

from utils.validation import TranscriptionError

logger = logging.getLogger(__name__)


def _get_client_and_model() -> tuple[AsyncOpenAI, str]:
    """
    Return an AsyncOpenAI client and model name.
    Supports Groq (free tier) and official OpenAI.
    """
    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key and groq_api_key.strip():
        logger.info("Using Groq Speech-to-Text (whisper-large-v3)")
        return (
            AsyncOpenAI(
                api_key=groq_api_key.strip(),
                base_url="https://api.groq.com/openai/v1",
            ),
            os.getenv("STT_MODEL", "whisper-large-v3"),
        )

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if openai_api_key and openai_api_key.strip():
        logger.info("Using OpenAI Speech-to-Text (whisper-1)")
        return (
            AsyncOpenAI(api_key=openai_api_key.strip()),
            os.getenv("STT_MODEL", "whisper-1"),
        )

    raise EnvironmentError(
        "Neither GROQ_API_KEY nor OPENAI_API_KEY is set. "
        "Please configure one in your .env file."
    )


async def transcribe_audio(audio_path: Path) -> str:
    """
    Transcribe an audio file using Whisper (via Groq or OpenAI).

    Args:
        audio_path: Path to the temporary audio file on disk.

    Returns:
        The full transcript as a plain string.

    Raises:
        TranscriptionError: If the API call fails or returns empty text.
    """
    client, model = _get_client_and_model()
    logger.info("Starting transcription for: %s with model: %s", audio_path.name, model)

    try:
        with audio_path.open("rb") as audio_file:
            response = await client.audio.transcriptions.create(
                model=model,
                file=audio_file,
                response_format="text",
            )
    except Exception as exc:
        logger.error("Transcription API error: %s", exc)
        raise TranscriptionError(f"Transcription failed: {exc}") from exc

    transcript: str = response.strip() if isinstance(response, str) else str(response).strip()

    if not transcript:
        raise TranscriptionError(
            "The transcription returned an empty result. "
            "The audio may be silent or in an unsupported format."
        )

    logger.info("Transcription complete — %d characters.", len(transcript))
    return transcript
