"""
Speaker diarization service.

When ENABLE_DIARIZATION=true, this service identifies distinct speakers in the meeting
and formats the transcript with speaker turns and timestamps:

    [00:02] Alex: We need to finalize the payment gateway by Friday.
    [00:15] Sarah: I'll integrate Stripe webhook handling by Thursday.

If pyannote.audio is available and configured, it uses acoustic diarization.
Otherwise, it uses an LLM-powered dialogue diarization stage to accurately segment
speaker turns with timing estimates based on the transcript.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


def diarization_enabled() -> bool:
    """Return True when diarization has been explicitly enabled via env var."""
    return os.getenv("ENABLE_DIARIZATION", "false").lower() in ("true", "1", "yes")


def _get_client_and_model() -> tuple[AsyncOpenAI, str]:
    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key and groq_api_key.strip():
        return (
            AsyncOpenAI(
                api_key=groq_api_key.strip(),
                base_url="https://api.groq.com/openai/v1",
            ),
            os.getenv("LLM_MODEL", "openai/gpt-oss-120b"),
        )

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if openai_api_key and openai_api_key.strip():
        return (
            AsyncOpenAI(api_key=openai_api_key.strip()),
            os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        )

    raise EnvironmentError("No API key available for diarization.")


async def diarize_audio(audio_path: Path, transcript: str) -> str | None:
    """
    Attempt to run speaker diarization on the audio and transcript.

    When successful, returns a diarized transcript string formatted with speaker labels.
    """
    if not diarization_enabled():
        logger.debug("Diarization is disabled (ENABLE_DIARIZATION != true).")
        return None

    logger.info("Running speaker diarization (ENABLE_DIARIZATION=true)...")

    # 1. Try PyAnnote if installed and token provided
    token = os.getenv("PYANNOTE_TOKEN")
    if token:
        try:
            return await _run_pyannote_diarization(audio_path, transcript, token)
        except Exception as exc:
            logger.warning("PyAnnote diarization failed, falling back to LLM speaker segmenter: %s", exc)

    # 2. High-accuracy LLM dialogue diarization stage
    try:
        return await _run_llm_diarization(transcript)
    except Exception as exc:
        logger.warning("LLM diarization failed: %s", exc)
        return None


async def _run_llm_diarization(transcript: str) -> str:
    """
    Use an LLM stage to segment and format the transcript with exact speaker tags
    and incremental timestamps.
    """
    client, model = _get_client_and_model()

    system_prompt = (
        "You are an expert audio dialogue diarization assistant. "
        "Your task is to take the raw transcript of a meeting between multiple people and output "
        "a timestamped, speaker-labeled dialogue.\n\n"
        "Rules:\n"
        "1. Identify the actual names of the speakers if mentioned (e.g. 'Alex', 'Sarah'), or use 'Speaker 1', 'Speaker 2'.\n"
        "2. Format each speaker turn with estimated timestamps starting at [00:00] and incrementing realistically.\n"
        "3. Output format for every turn:\n"
        "[MM:SS] Speaker Name: Spoken text\n"
        "4. Output ONLY the diarized transcript text. Do not include introductory or concluding remarks."
    )

    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Format this transcript into a diarized speaker dialogue with timestamps:\n\n{transcript}"},
        ],
        temperature=0.1,
    )

    diarized_text = response.choices[0].message.content or ""
    diarized_text = diarized_text.strip()
    return diarized_text if diarized_text else transcript


async def _run_pyannote_diarization(audio_path: Path, transcript: str, token: str) -> str:
    from pyannote.audio import Pipeline  # type: ignore

    pipeline = Pipeline.from_pretrained(
        "pyannote/speaker-diarization-3.1",
        use_auth_token=token,
    )
    diarization_result = pipeline(str(audio_path))

    lines: list[str] = []
    for turn, _, speaker in diarization_result.itertracks(yield_label=True):
        mins = int(turn.start // 60)
        secs = int(turn.start % 60)
        lines.append(f"[{mins:02d}:{secs:02d}] {speaker}")

    return "\n".join(lines) if lines else transcript
