"""
Summarisation service — sends the meeting transcript to Groq (Llama-3.3) or OpenAI GPT
and returns a validated MeetingAnalysis object.

Long transcripts are automatically chunked; intermediate summaries are merged
into a single final analysis.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path

from openai import AsyncOpenAI

from models.schemas import ActionItem, MeetingAnalysis
from utils.json_parser import parse_and_validate_analysis
from utils.validation import SummarizationError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

PROMPT_FILE = Path(__file__).parent.parent / "prompts" / "meeting_summary.txt"

MAX_TRANSCRIPT_CHARS = 24_000   # ~6 000 tokens
CHUNK_OVERLAP_CHARS = 500        # Overlap to preserve context across chunks


def _get_client_and_model() -> tuple[AsyncOpenAI, str]:
    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key and groq_api_key.strip():
        logger.info("Using Groq LLM (llama-3.3-70b-versatile)")
        return (
            AsyncOpenAI(
                api_key=groq_api_key.strip(),
                base_url="https://api.groq.com/openai/v1",
            ),
            os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
        )

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if openai_api_key and openai_api_key.strip():
        logger.info("Using OpenAI LLM (gpt-4o-mini)")
        return (
            AsyncOpenAI(api_key=openai_api_key.strip()),
            os.getenv("OPENAI_MODEL", os.getenv("LLM_MODEL", "gpt-4o-mini")),
        )

    raise EnvironmentError("Neither GROQ_API_KEY nor OPENAI_API_KEY is set.")


def _load_prompt() -> str:
    """Load the system prompt from the prompts directory."""
    if PROMPT_FILE.exists():
        return PROMPT_FILE.read_text(encoding="utf-8")
    logger.warning("Prompt file not found at %s; using inline fallback.", PROMPT_FILE)
    return _fallback_prompt()


def _fallback_prompt() -> str:
    return (
        "You are an AI meeting analyst. "
        "Analyze the transcript and return structured JSON as described."
    )


def _chunk_transcript(transcript: str) -> list[str]:
    """
    Split a long transcript into overlapping chunks that fit the LLM window.
    """
    if len(transcript) <= MAX_TRANSCRIPT_CHARS:
        return [transcript]

    chunks: list[str] = []
    start = 0
    while start < len(transcript):
        end = start + MAX_TRANSCRIPT_CHARS
        chunks.append(transcript[start:end])
        if end >= len(transcript):
            break
        start = end - CHUNK_OVERLAP_CHARS

    logger.info("Transcript split into %d chunks.", len(chunks))
    return chunks


async def _call_llm(client: AsyncOpenAI, model: str, system_prompt: str, user_message: str) -> str:
    """
    Single LLM call. Returns the raw text content from the model.
    Raises SummarizationError on API failure.
    """
    try:
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.2,        # low temperature for factual extraction
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or ""
    except Exception as exc:
        logger.error("LLM API error: %s", exc)
        raise SummarizationError(f"LLM call failed: {exc}") from exc


def _merge_analyses(analyses: list[MeetingAnalysis]) -> MeetingAnalysis:
    """
    Merge multiple per-chunk MeetingAnalysis objects into one.
    Topics, decisions, action items etc. are de-duplicated by content.
    """
    if len(analyses) == 1:
        return analyses[0]

    merged_topics: list[str] = []
    merged_decisions: list[str] = []
    merged_actions: list[ActionItem] = []
    merged_questions: list[str] = []
    merged_risks: list[str] = []
    summaries: list[str] = []

    seen_topics: set[str] = set()
    seen_decisions: set[str] = set()
    seen_questions: set[str] = set()
    seen_risks: set[str] = set()

    for analysis in analyses:
        summaries.append(analysis.executive_summary)

        for t in analysis.key_topics:
            if t.lower() not in seen_topics:
                seen_topics.add(t.lower())
                merged_topics.append(t)

        for d in analysis.key_decisions:
            if d.lower() not in seen_decisions:
                seen_decisions.add(d.lower())
                merged_decisions.append(d)

        merged_actions.extend(analysis.action_items)

        for q in analysis.open_questions:
            if q.lower() not in seen_questions:
                seen_questions.add(q.lower())
                merged_questions.append(q)

        for r in analysis.risks_or_blockers:
            if r.lower() not in seen_risks:
                seen_risks.add(r.lower())
                merged_risks.append(r)

    combined_summary = " ".join(summaries)
    return MeetingAnalysis(
        executive_summary=combined_summary,
        key_topics=merged_topics,
        key_decisions=merged_decisions,
        action_items=merged_actions,
        open_questions=merged_questions,
        risks_or_blockers=merged_risks,
    )


async def summarize_transcript(transcript: str) -> MeetingAnalysis:
    """
    Generate a structured meeting analysis from a transcript.

    Args:
        transcript: The full meeting transcript.

    Returns:
        A validated MeetingAnalysis instance.

    Raises:
        SummarizationError: On API failure or invalid JSON from the LLM.
    """
    client, model = _get_client_and_model()
    system_prompt = _load_prompt()
    chunks = _chunk_transcript(transcript)

    analyses: list[MeetingAnalysis] = []

    for idx, chunk in enumerate(chunks, start=1):
        logger.info("Summarising chunk %d / %d with %s …", idx, len(chunks), model)
        user_message = (
            f"Meeting transcript (part {idx} of {len(chunks)}):\n\n{chunk}"
        )
        raw_json = await _call_llm(client, model, system_prompt, user_message)
        analysis = parse_and_validate_analysis(raw_json)
        analyses.append(analysis)

    final = _merge_analyses(analyses)
    logger.info("Summarisation complete.")
    return final
