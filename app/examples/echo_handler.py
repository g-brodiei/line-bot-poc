"""
Default message handlers -- echo bot.

This is the handler loaded by the webhook dispatcher out of the box.
Replace or extend these functions to build your own bot logic.

LINE docs: https://developers.line.biz/en/docs/messaging-api/receiving-messages/
"""

import logging

from linebot.v3.webhooks import (
    FollowEvent,
    MessageEvent,
    PostbackEvent,
    UnfollowEvent,
)

from app.services.line_service import line_service
from app.services.message_logger import MessageLogger

logger = logging.getLogger(__name__)


async def handle_text_message(event: MessageEvent, msg_logger: MessageLogger) -> None:
    """
    Echo the user's text message back.

    This handler is called by dispatch_event only for text messages.
    Replace this function with your own logic (e.g. NLP, FAQ matching,
    LLM integration) to build a smarter bot.
    """
    user_id = event.source.user_id
    message = event.message
    text = message.text

    # Log incoming
    await msg_logger.log_incoming(
        user_id=user_id,
        message_id=message.id,
        message_type="text",
        content=text,
    )

    # Echo back
    reply_text = f"You said: {text}"
    await line_service.reply_message(
        reply_token=event.reply_token,
        messages=[line_service.create_text_message(reply_text)],
    )

    # Log outgoing
    await msg_logger.log_outgoing(user_id=user_id, content=reply_text)


async def handle_non_text_message(
    event: MessageEvent, msg_logger: MessageLogger
) -> None:
    """Acknowledge a non-text message (image, sticker, location, etc.)."""
    user_id = event.source.user_id
    msg_type = event.message.type if hasattr(event.message, "type") else "unknown"

    await msg_logger.log_incoming(
        user_id=user_id,
        message_id=getattr(event.message, "id", None),
        message_type=msg_type,
        content=f"[{msg_type} message]",
    )

    reply_text = f"Got your {msg_type} message!"
    await line_service.reply_message(
        reply_token=event.reply_token,
        messages=[line_service.create_text_message(reply_text)],
    )
    await msg_logger.log_outgoing(user_id=user_id, content=reply_text)


async def handle_follow(event: FollowEvent, msg_logger: MessageLogger) -> None:
    """Send a welcome message when a user adds the bot as a friend."""
    user_id = event.source.user_id
    if not user_id:
        return

    logger.info(f"New follower: {user_id[:10]}...")

    welcome = (
        "Welcome! This is a LINE Bot PoC.\n\n"
        "Send me any text and I will echo it back.\n"
        "Try sending a sticker or image too!"
    )
    await line_service.reply_message(
        reply_token=event.reply_token,
        messages=[line_service.create_text_message(welcome)],
    )
    await msg_logger.log_outgoing(user_id=user_id, content=welcome)


async def handle_unfollow(event: UnfollowEvent, msg_logger: MessageLogger) -> None:
    """Log when a user blocks/unfollows the bot."""
    user_id = event.source.user_id
    if user_id:
        logger.info(f"User unfollowed: {user_id[:10]}...")


async def handle_postback(event: PostbackEvent, msg_logger: MessageLogger) -> None:
    """Acknowledge a postback action (button click, datetime picker, etc.)."""
    user_id = event.source.user_id
    if not user_id:
        return

    data = event.postback.data if hasattr(event.postback, "data") else ""
    logger.info(f"Postback from {user_id[:10]}: {data}")

    reply_text = f"Received postback: {data}"
    await line_service.reply_message(
        reply_token=event.reply_token,
        messages=[line_service.create_text_message(reply_text)],
    )
    await msg_logger.log_outgoing(user_id=user_id, content=reply_text)
