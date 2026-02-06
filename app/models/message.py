"""MessageLog model -- flat log of incoming and outgoing LINE messages."""

import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Index, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class MessageLog(Base):
    """
    Simple flat message log.

    Stores every incoming and outgoing message for analytics and debugging.
    No foreign keys, no domain coupling -- just a log.
    """

    __tablename__ = "message_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    line_user_id: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        comment="LINE user ID",
    )
    line_message_id: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        comment="Original LINE message ID (incoming only)",
    )
    direction: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        comment="'incoming' or 'outgoing'",
    )
    message_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="text",
        comment="LINE message type (text, image, sticker, etc.)",
    )
    content: Mapped[str] = mapped_column(
        Text,
        default="",
        comment="Message text or description",
    )
    reply_content: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Bot reply content (for incoming messages)",
    )
    metadata_: Mapped[dict | None] = mapped_column(
        "metadata",
        JSON,
        nullable=True,
        comment="Additional data (sticker IDs, image URLs, etc.)",
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    __table_args__ = (
        Index("ix_message_logs_line_user_id", "line_user_id"),
        Index("ix_message_logs_line_message_id", "line_message_id"),
        Index("ix_message_logs_timestamp", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<MessageLog(id={self.id}, direction={self.direction}, type={self.message_type})>"
