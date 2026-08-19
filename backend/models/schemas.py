"""
Pydantic schemas for request validation and API response serialisation.

These schemas are intentionally separate from the SQLAlchemy ORM model so
that the API contract and the database representation can evolve independently.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Action item — used inside MeetingAnalysis
# ---------------------------------------------------------------------------

class ActionItem(BaseModel):
    """Represents a single concrete task extracted from the meeting."""

    task: str = Field(..., description="Clear description of the task.")
    owner: str = Field(default="Unassigned", description="Person responsible.")
    deadline: str = Field(default="Not specified", description="Due date or timeframe.")
    priority: str = Field(default="Medium", description="High / Medium / Low.")


# ---------------------------------------------------------------------------
# LLM analysis output — the structured JSON the AI produces
# ---------------------------------------------------------------------------

class MeetingAnalysis(BaseModel):
    """Validated structured output from the LLM summarisation step."""

    executive_summary: str = Field(..., description="Concise executive summary.")
    key_topics: list[str] = Field(default_factory=list)
    key_decisions: list[str] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    risks_or_blockers: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# API response schemas
# ---------------------------------------------------------------------------

class MeetingResponse(BaseModel):
    """Full meeting detail returned by GET /api/meetings/{id} and POST."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    file_size_bytes: int | None = None
    duration_seconds: float | None = None
    status: str
    error_message: str | None = None

    transcript: str | None = None
    diarized_transcript: str | None = None

    executive_summary: str | None = None
    key_topics: list[Any] | None = None
    key_decisions: list[Any] | None = None
    action_items: list[Any] | None = None
    open_questions: list[Any] | None = None
    risks_or_blockers: list[Any] | None = None

    created_at: datetime
    updated_at: datetime


class MeetingListItem(BaseModel):
    """Compact representation used in GET /api/meetings (history list)."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    status: str
    created_at: datetime
    action_item_count: int = 0
    summary_preview: str = ""

    @classmethod
    def from_meeting(cls, meeting: Any) -> "MeetingListItem":
        return cls(
            id=meeting.id,
            filename=meeting.filename,
            status=meeting.status,
            created_at=meeting.created_at,
            action_item_count=meeting.action_item_count(),
            summary_preview=meeting.summary_preview(),
        )


class ErrorResponse(BaseModel):
    """Standard error envelope."""

    detail: str
    code: str | None = None


class ProcessingStatusUpdate(BaseModel):
    """
    Represents a single processing stage update.
    Used for the step-by-step status reporting in the pipeline.
    """

    stage: str          # e.g. "transcription"
    message: str        # Human-readable message
    success: bool
