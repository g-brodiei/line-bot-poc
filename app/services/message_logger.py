"""Optional message logger -- stores messages to the database when available."""

import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import MessageLog

logger = logging.getLogger(__name__)


class MessageLogger:
    """
    Logs incoming and outgoing LINE messages to the database.

    All methods are no-ops when db is None (database disabled).
    """

    def __init__(self, db: AsyncSession | None) -> None:
        self._db = db

    async def log_incoming(
        self,
        user_id: str,
        message_id: str | None,
        message_type: str,
        content: str,
    ) -> None:
        """Log an incoming message from a user."""
        if self._db is None:
            return

        entry = MessageLog(
            line_user_id=user_id,
            line_message_id=message_id,
            direction="incoming",
            message_type=message_type,
            content=content,
        )
        self._db.add(entry)
        await self._db.flush()
        logger.debug(f"Logged incoming message from {user_id[:10]}...")

    async def log_outgoing(
        self,
        user_id: str,
        content: str,
        message_type: str = "text",
    ) -> None:
        """Log an outgoing message sent by the bot."""
        if self._db is None:
            return

        entry = MessageLog(
            line_user_id=user_id,
            direction="outgoing",
            message_type=message_type,
            content=content,
        )
        self._db.add(entry)
        await self._db.flush()
        logger.debug(f"Logged outgoing message to {user_id[:10]}...")
