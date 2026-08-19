"""
SQLAlchemy ORM model for a processed meeting.

JSON arrays (key_topics, key_decisions, action_items, open_questions,
risks_or_blockers) are stored as JSON text in the SQLite column and
transparently serialised/deserialised via SQLAlchemy's JSON type.
"""

import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import JSON, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database.database import Base


class Meeting(Base):
    """Represents one uploaded and processed meeting recording."""

    __tablename__ = "meetings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # ── File metadata ──────────────────────────────────────────────────────
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)

    # ── Processing status ──────────────────────────────────────────────────
    status: Mapped[str] = mapped_column(
        String(50), nullable=False, default="processing"
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # ── Transcription ──────────────────────────────────────────────────────
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    diarized_transcript: Mapped[str | None] = mapped_column(Text, nullable=True)

    # ── AI Analysis ───────────────────────────────────────────────────────
    executive_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    key_topics: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    key_decisions: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    action_items: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    open_questions: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)
    risks_or_blockers: Mapped[list[Any] | None] = mapped_column(JSON, nullable=True)

    # ── Timestamps ─────────────────────────────────────────────────────────
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # ── Helpers ────────────────────────────────────────────────────────────
    def action_item_count(self) -> int:
        if self.action_items and isinstance(self.action_items, list):
            return len(self.action_items)
        return 0

    def summary_preview(self, max_chars: int = 150) -> str:
        if not self.executive_summary:
            return ""
        text = self.executive_summary
        return text if len(text) <= max_chars else text[:max_chars].rstrip() + "…"

    def __repr__(self) -> str:
        return f"<Meeting id={self.id} filename={self.filename!r} status={self.status!r}>"
