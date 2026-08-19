"""
JSON parsing and validation utilities for LLM responses.

The LLM is instructed to return JSON via the `response_format=json_object`
parameter, but its content still needs to be validated against our schema.
This module handles that safely without crashing the pipeline.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from pydantic import ValidationError

from models.schemas import ActionItem, MeetingAnalysis
from utils.validation import JSONParseError

logger = logging.getLogger(__name__)


def parse_and_validate_analysis(raw_json: str) -> MeetingAnalysis:
    """
    Parse a raw JSON string from the LLM into a validated MeetingAnalysis.

    Steps:
      1. JSON decode — raises JSONParseError on malformed JSON.
      2. Normalise the structure (handle common LLM deviations).
      3. Validate with Pydantic.

    Args:
        raw_json: Raw string content from the LLM response.

    Returns:
        A fully validated MeetingAnalysis instance.

    Raises:
        JSONParseError: If the JSON is malformed or fails Pydantic validation.
    """
    if not raw_json or not raw_json.strip():
        raise JSONParseError("The LLM returned an empty response.")

    try:
        data: dict[str, Any] = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse LLM JSON: %s\nRaw: %.500s", exc, raw_json)
        raise JSONParseError(
            f"The AI returned invalid JSON: {exc}. "
            "This is usually a transient error — please try again."
        ) from exc

    # Normalise common LLM structural variations
    data = _normalise_structure(data)

    try:
        analysis = MeetingAnalysis.model_validate(data)
    except ValidationError as exc:
        logger.error("MeetingAnalysis validation failed: %s", exc)
        raise JSONParseError(
            f"The AI response did not match the expected schema: {exc}"
        ) from exc

    return analysis


def _normalise_structure(data: dict[str, Any]) -> dict[str, Any]:
    """
    Coerce common LLM response variations into the expected schema.

    Handles cases such as:
    - String values where lists are expected (split on newlines).
    - `action_items` as a list of strings instead of dicts.
    - Missing top-level fields (fill with sensible defaults).
    """
    # Ensure top-level fields exist
    defaults: dict[str, Any] = {
        "executive_summary": "",
        "key_topics": [],
        "key_decisions": [],
        "action_items": [],
        "open_questions": [],
        "risks_or_blockers": [],
    }
    for key, default in defaults.items():
        if key not in data:
            data[key] = default

    # Convert string fields to lists where lists are expected
    list_fields = ["key_topics", "key_decisions", "open_questions", "risks_or_blockers"]
    for field in list_fields:
        if isinstance(data[field], str):
            data[field] = [line.strip() for line in data[field].splitlines() if line.strip()]

    # Normalise action_items
    raw_items = data.get("action_items", [])
    if isinstance(raw_items, list):
        normalised: list[dict[str, Any]] = []
        for item in raw_items:
            if isinstance(item, str):
                # Simple string — treat as task description
                normalised.append({
                    "task": item,
                    "owner": "Unassigned",
                    "deadline": "Not specified",
                    "priority": "Medium",
                })
            elif isinstance(item, dict):
                # Fill missing fields with defaults
                normalised.append({
                    "task": item.get("task", item.get("description", "Unknown task")),
                    "owner": item.get("owner", item.get("assignee", "Unassigned")),
                    "deadline": item.get("deadline", item.get("due_date", "Not specified")),
                    "priority": item.get("priority", "Medium"),
                })
        data["action_items"] = normalised
    else:
        data["action_items"] = []

    return data


def safe_json_dumps(obj: Any) -> str:
    """Serialise an object to JSON string, handling non-serialisable types gracefully."""
    try:
        return json.dumps(obj, ensure_ascii=False, default=str)
    except (TypeError, ValueError) as exc:
        logger.error("JSON serialisation error: %s", exc)
        return json.dumps({})
