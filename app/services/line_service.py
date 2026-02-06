"""LINE Messaging API service."""

import base64
import hashlib
import hmac
import logging
from typing import Any

from linebot.v3 import WebhookParser
from linebot.v3.messaging import (
    ApiClient,
    Configuration,
    FlexBubble,
    FlexMessage,
    MessagingApi,
    PushMessageRequest,
    QuickReply,
    QuickReplyItem,
    ReplyMessageRequest,
    StickerMessage,
    TextMessage,
)
from linebot.v3.exceptions import InvalidSignatureError

from app.config import settings

logger = logging.getLogger(__name__)


class LineService:
    """
    Service for interacting with LINE Messaging API.

    Handles:
    - Webhook signature verification
    - Sending messages (reply and push)
    - Getting user profiles
    - Helper methods for creating various message types
    """

    def __init__(self) -> None:
        """Initialize LINE API clients."""
        self._configuration = Configuration(
            access_token=settings.line_channel_access_token
        )
        self._parser = WebhookParser(settings.line_channel_secret)

    @property
    def is_configured(self) -> bool:
        """Check if LINE credentials are configured."""
        return settings.line_configured

    def verify_signature(self, body: bytes, signature: str) -> bool:
        """
        Verify LINE webhook signature.

        Args:
            body: Raw request body
            signature: X-Line-Signature header value

        Returns:
            True if signature is valid
        """
        if not settings.line_channel_secret:
            logger.warning("LINE channel secret not configured")
            return False

        hash_value = hmac.new(
            settings.line_channel_secret.encode("utf-8"),
            body,
            hashlib.sha256,
        ).digest()
        computed_signature = base64.b64encode(hash_value).decode("utf-8")

        return hmac.compare_digest(signature, computed_signature)

    def parse_events(self, body: str, signature: str) -> list[Any]:
        """
        Parse webhook events from request body.

        Args:
            body: Request body as string
            signature: X-Line-Signature header value

        Returns:
            List of parsed events

        Raises:
            InvalidSignatureError: If signature is invalid
        """
        try:
            return self._parser.parse(body, signature)
        except InvalidSignatureError:
            logger.error("Invalid LINE webhook signature")
            raise

    async def reply_message(
        self,
        reply_token: str,
        messages: list[Any],
    ) -> None:
        """
        Reply to a message using the reply token.

        Args:
            reply_token: Reply token from the event
            messages: List of Message objects (TextMessage, FlexMessage, etc.)
        """
        if not self.is_configured:
            logger.warning("LINE not configured, skipping reply")
            return

        with ApiClient(self._configuration) as api_client:
            messaging_api = MessagingApi(api_client)
            try:
                messaging_api.reply_message(
                    ReplyMessageRequest(
                        reply_token=reply_token,
                        messages=messages,
                    )
                )
                logger.debug(f"Replied to message with token: {reply_token[:10]}...")
            except Exception as e:
                logger.error(f"Failed to reply to message: {e}")
                raise

    async def push_message(
        self,
        user_id: str,
        messages: list[Any],
    ) -> None:
        """
        Push a message to a user (not in reply to an event).

        Args:
            user_id: LINE user ID
            messages: List of Message objects (TextMessage, FlexMessage, etc.)
        """
        if not self.is_configured:
            logger.warning("LINE not configured, skipping push message")
            return

        with ApiClient(self._configuration) as api_client:
            messaging_api = MessagingApi(api_client)
            try:
                messaging_api.push_message(
                    PushMessageRequest(
                        to=user_id,
                        messages=messages,
                    )
                )
                logger.debug(f"Pushed message to user: {user_id[:10]}...")
            except Exception as e:
                logger.error(f"Failed to push message: {e}")
                raise

    async def get_profile(self, user_id: str) -> dict | None:
        """
        Get a user's LINE profile.

        Args:
            user_id: LINE user ID

        Returns:
            User profile dict or None if failed
        """
        if not self.is_configured:
            logger.warning("LINE not configured, cannot get profile")
            return None

        with ApiClient(self._configuration) as api_client:
            messaging_api = MessagingApi(api_client)
            try:
                profile = messaging_api.get_profile(user_id)
                return {
                    "user_id": profile.user_id,
                    "display_name": profile.display_name,
                    "picture_url": profile.picture_url,
                    "status_message": profile.status_message,
                }
            except Exception as e:
                logger.error(f"Failed to get user profile: {e}")
                return None

    # ── Message creation helpers ──────────────────────────────────────

    def create_text_message(self, text: str) -> TextMessage:
        """Create a simple text message."""
        return TextMessage(text=text)

    def create_sticker_message(
        self, package_id: str, sticker_id: str
    ) -> StickerMessage:
        """
        Create a sticker message.

        Browse stickers: https://developers.line.biz/en/docs/messaging-api/sticker-list/
        """
        return StickerMessage(packageId=package_id, stickerId=sticker_id)

    def create_flex_message(self, alt_text: str, contents: FlexBubble) -> FlexMessage:
        """
        Create a Flex Message from a FlexBubble (or FlexCarousel).

        See app/examples/flex_message.py for ready-made templates.
        """
        return FlexMessage(altText=alt_text, contents=contents)

    def create_quick_reply_items(self, items: list[QuickReplyItem]) -> QuickReply:
        """
        Wrap QuickReplyItem list into a QuickReply object.

        Attach to any message's quick_reply parameter.
        """
        return QuickReply(items=items)


# Singleton instance
line_service = LineService()
