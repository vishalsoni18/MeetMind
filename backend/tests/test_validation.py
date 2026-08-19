"""
Tests for audio and transcript validation utilities.
"""

import pytest
from utils.validation import (
    AudioValidationError,
    TranscriptionError,
    validate_audio_file,
    validate_transcript,
    MAX_FILE_SIZE_BYTES,
    SUPPORTED_AUDIO_EXTENSIONS,
)


# ---------------------------------------------------------------------------
# validate_audio_file
# ---------------------------------------------------------------------------

class TestValidateAudioFile:

    def test_valid_mp3(self):
        """Standard MP3 file should pass without error."""
        validate_audio_file("meeting.mp3", 1024 * 1024, "audio/mpeg")

    def test_valid_wav(self):
        validate_audio_file("recording.wav", 500_000, "audio/wav")

    def test_valid_m4a(self):
        validate_audio_file("call.m4a", 2 * 1024 * 1024, "audio/x-m4a")

    def test_valid_webm(self):
        validate_audio_file("browser.webm", 800_000, "audio/webm")

    def test_empty_file_rejected(self):
        with pytest.raises(AudioValidationError, match="empty"):
            validate_audio_file("empty.mp3", 0)

    def test_oversized_file_rejected(self):
        too_large = MAX_FILE_SIZE_BYTES + 1
        with pytest.raises(AudioValidationError, match="too large"):
            validate_audio_file("big.mp3", too_large)

    def test_unsupported_extension_rejected(self):
        with pytest.raises(AudioValidationError, match="Unsupported"):
            validate_audio_file("document.pdf", 1024)

    def test_txt_extension_rejected(self):
        with pytest.raises(AudioValidationError, match="Unsupported"):
            validate_audio_file("transcript.txt", 2048)

    def test_unknown_mime_type_allowed_by_extension(self):
        """Wrong MIME type should only warn, not raise — extension is the gate."""
        # Should not raise
        validate_audio_file("meeting.mp3", 1024, "application/octet-stream")

    def test_exactly_at_size_limit(self):
        """File at exactly the limit should be allowed."""
        validate_audio_file("meeting.wav", MAX_FILE_SIZE_BYTES)

    def test_all_supported_extensions_pass(self):
        for ext in SUPPORTED_AUDIO_EXTENSIONS:
            validate_audio_file(f"file{ext}", 1024)


# ---------------------------------------------------------------------------
# validate_transcript
# ---------------------------------------------------------------------------

class TestValidateTranscript:

    def test_valid_transcript(self):
        validate_transcript("This is a valid meeting transcript with plenty of content.")

    def test_empty_transcript_rejected(self):
        with pytest.raises(TranscriptionError, match="empty"):
            validate_transcript("")

    def test_whitespace_only_rejected(self):
        with pytest.raises(TranscriptionError, match="empty"):
            validate_transcript("   \n\t  ")

    def test_too_short_rejected(self):
        with pytest.raises(TranscriptionError, match="too short"):
            validate_transcript("Hi.")

    def test_exactly_minimum_length(self):
        """Transcript at exactly MIN_TRANSCRIPT_CHARS should pass."""
        from utils.validation import MIN_TRANSCRIPT_CHARS
        validate_transcript("a" * MIN_TRANSCRIPT_CHARS)
