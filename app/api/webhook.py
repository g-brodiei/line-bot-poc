"""LINE webhook endpoint."""

import logging

from fastapi import APIRouter, Header, HTTPException, Request, status
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.webhooks import (
    FollowEvent,
    MessageEvent,
    PostbackEvent,
    TextMessageContent,
    UnfollowEvent,
)

from app.db.session import DbSession
from app.examples.echo_handler import (
    handle_follow,
    handle_non_text_message,
    handle_postback,
    handle_text_message,
    handle_unfollow,
)
from app.services.line_service import line_service
from app.services.message_logger import MessageLogger

logger = logging.getLogger(__name__)

router = APIRouter(tags=["webhook"])


@router.post("/webhook")
async def line_webhook(
    request: Request,
    db: DbSession,
    x_line_signature: str = Header(..., alias="X-Line-Signature"),
) -> dict:
    """
    LINE webhook endpoint.

    Receives events from LINE platform and processes them.
    Must respond within 10 seconds or LINE will retry.

    Args:
        request: FastAPI request object
        db: Database session (None when database is disabled)
        x_line_signature: LINE signature header for verification

    Returns:
        Empty dict (LINE expects 200 OK with any body)
    """
    # Get raw body for signature verification
    body = await request.body()
    body_str = body.decode("utf-8")

    logger.debug(f"Received webhook: {body_str[:200]}...")

    # Verify signature
    if not line_service.verify_signature(body, x_line_signature):
        logger.warning("Invalid LINE signature")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature",
        )

    # Parse events
    try:
        events = line_service.parse_events(body_str, x_line_signature)
    except InvalidSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature",
        )

    # Create message logger (no-ops when db is None)
    msg_logger = MessageLogger(db)

    # Process each event
    for event in events:
        try:
            await dispatch_event(event, msg_logger)
        except Exception as e:
            # Log but don't fail -- LINE will retry otherwise
            logger.error(f"Error processing event: {e}", exc_info=True)

    return {}


async def dispatch_event(event, msg_logger: MessageLogger) -> None:
    """
    Route a LINE event to the appropriate handler.

    To customize, swap the handler imports at the top of this file.
    """
    if isinstance(event, MessageEvent):
        if isinstance(event.message, TextMessageContent):
            await handle_text_message(event, msg_logger)
        else:
            await handle_non_text_message(event, msg_logger)
    elif isinstance(event, FollowEvent):
        await handle_follow(event, msg_logger)
    elif isinstance(event, UnfollowEvent):
        await handle_unfollow(event, msg_logger)
    elif isinstance(event, PostbackEvent):
        await handle_postback(event, msg_logger)
    else:
        logger.debug(f"Unhandled event type: {type(event)}")
