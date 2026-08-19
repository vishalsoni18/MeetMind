"""
Storage service — CRUD helpers for the Meeting model.

All functions operate within a provided AsyncSession so they can be composed
inside a single database transaction when needed.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.meeting import Meeting
from models.schemas import MeetingAnalysis

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------

async def create_meeting(
    db: AsyncSession,
    *,
    filename: str,
    file_size_bytes: int | None = None,
) -> Meeting:
    """
    Insert a new meeting row with status='processing'.

    Returns the persisted Meeting ORM object (with id assigned).
    """
    meeting = Meeting(
        filename=filename,
        file_size_bytes=file_size_bytes,
        status="processing",
    )
    db.add(meeting)
    await db.commit()
    await db.refresh(meeting)
    logger.info("Created meeting id=%d filename=%r", meeting.id, filename)
    return meeting


# ---------------------------------------------------------------------------
# Update helpers
# ---------------------------------------------------------------------------

async def update_transcript(
    db: AsyncSession,
    meeting: Meeting,
    *,
    transcript: str,
    diarized_transcript: str | None = None,
) -> None:
    """Persist the transcript after the transcription step."""
    meeting.transcript = transcript
    meeting.diarized_transcript = diarized_transcript
    meeting.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(meeting)


async def update_analysis(
    db: AsyncSession,
    meeting: Meeting,
    analysis: MeetingAnalysis,
) -> None:
    """Persist the LLM-generated structured analysis."""
    meeting.executive_summary = analysis.executive_summary
    meeting.key_topics = analysis.key_topics
    meeting.key_decisions = analysis.key_decisions
    meeting.action_items = [item.model_dump() for item in analysis.action_items]
    meeting.open_questions = analysis.open_questions
    meeting.risks_or_blockers = analysis.risks_or_blockers
    meeting.status = "completed"
    meeting.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(meeting)


async def mark_failed(
    db: AsyncSession,
    meeting: Meeting,
    error_message: str,
) -> None:
    """Mark a meeting as failed with a descriptive error message."""
    meeting.status = "failed"
    meeting.error_message = error_message
    meeting.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(meeting)


# ---------------------------------------------------------------------------
# Read
# ---------------------------------------------------------------------------

async def get_meeting(db: AsyncSession, meeting_id: int) -> Meeting | None:
    """Fetch a single meeting by primary key. Returns None if not found."""
    result = await db.execute(select(Meeting).where(Meeting.id == meeting_id))
    return result.scalar_one_or_none()


async def list_meetings(
    db: AsyncSession,
    *,
    limit: int = 50,
    offset: int = 0,
) -> Sequence[Meeting]:
    """Return meetings ordered newest-first (paginated)."""
    result = await db.execute(
        select(Meeting)
        .order_by(Meeting.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------

async def delete_meeting(db: AsyncSession, meeting_id: int) -> bool:
    """
    Delete a meeting by id.

    Returns True if the row existed and was deleted, False otherwise.
    """
    meeting = await get_meeting(db, meeting_id)
    if meeting is None:
        return False
    await db.delete(meeting)
    await db.commit()
    logger.info("Deleted meeting id=%d", meeting_id)
    return True
