"""
Validation utilities for audio files and transcripts.

Custom exception hierarchy keeps error handling explicit and avoids leaking
internal details to the HTTP layer.
"""

from __future__ import annotations

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Supported formats
# ---------------------------------------------------------------------------

SUPPORTED_AUDIO_MIME_TYPES: frozenset[str] = frozenset(
    {
        "audio/mpeg",          # .mp3
        "audio/mp3",
        "audio/wav",           # .wav
        "audio/x-wav",
        "audio/wave",
        "audio/mp4",           # .m4a
        "audio/x-m4a",
        "audio/m4a",
        "audio/webm",          # .webm
        "video/webm",
        "audio/ogg",           # .ogg
        "audio/flac",          # .flac
    }
)

SUPPORTED_AUDIO_EXTENSIONS: frozenset[str] = frozenset(
    {".mp3", ".wav", ".m4a", ".webm", ".ogg", ".flac"}
)

# 50 MB hard limit
MAX_FILE_SIZE_BYTES: int = 50 * 1024 * 1024

# Minimum useful transcript length
MIN_TRANSCRIPT_CHARS: int = 10


# ---------------------------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------------------------

class MeetMindError(Exception):
    """Base error class for all MeetMind domain errors."""


class AudioValidationError(MeetMindError):
    """Raised when an uploaded audio file fails validation."""


class TranscriptionError(MeetMindError):
    """Raised when speech-to-text transcription fails."""


class SummarizationError(MeetMindError):
    """Raised when LLM summarisation fails."""


class JSONParseError(MeetMindError):
    """Raised when the LLM response cannot be parsed as valid analysis JSON."""


# ---------------------------------------------------------------------------
# Validation functions
# ---------------------------------------------------------------------------

def validate_audio_file(
    filename: str,
    file_size_bytes: int,
    content_type: str | None = None,
) -> None:
    """
    Validate an uploaded audio file before it is processed.

    Args:
        filename:      Original filename from the upload.
        file_size_bytes: Size of the uploaded file in bytes.
        content_type:  MIME type reported by the client (may be None).

    Raises:
        AudioValidationError: If any check fails.
    """
    # 1. File size
    if file_size_bytes == 0:
        raise AudioValidationError("The uploaded file is empty.")
    if file_size_bytes > MAX_FILE_SIZE_BYTES:
        max_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        actual_mb = file_size_bytes / (1024 * 1024)
        raise AudioValidationError(
            f"File is too large ({actual_mb:.1f} MB). Maximum allowed is {max_mb} MB."
        )

    # 2. Extension check
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_AUDIO_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_AUDIO_EXTENSIONS))
        raise AudioValidationError(
            f"Unsupported file type '{suffix}'. "
            f"Supported formats: {supported}."
        )

    # 3. MIME type check (best-effort; browsers sometimes send incorrect types)
    if content_type and content_type not in SUPPORTED_AUDIO_MIME_TYPES:
        # Only warn — extension check already guards the hard gate.
        logger.warning(
            "Unexpected content-type '%s' for file '%s'. Proceeding based on extension.",
            content_type,
            filename,
        )

    logger.debug("Audio file validated OK: %s (%d bytes)", filename, file_size_bytes)


def validate_transcript(transcript: str) -> None:
    """
    Ensure the transcript is usable before sending it to the LLM.

    Raises:
        TranscriptionError: If the transcript is empty or too short.
    """
    stripped = transcript.strip()
    if not stripped:
        raise TranscriptionError(
            "The transcript is empty. The audio may be silent or inaudible."
        )
    if len(stripped) < MIN_TRANSCRIPT_CHARS:
        raise TranscriptionError(
            f"The transcript is too short ({len(stripped)} characters) to analyse. "
            "Please use a longer or clearer recording."
        )
