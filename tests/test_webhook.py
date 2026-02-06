"""Tests for LINE webhook endpoint."""

import base64
import hashlib
import hmac
import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.config import settings


def create_line_signature(body: bytes, secret: str) -> str:
    """Create a valid LINE webhook signature."""
    hash_value = hmac.new(
        secret.encode("utf-8"),
        body,
        hashlib.sha256,
    ).digest()
    return base64.b64encode(hash_value).decode("utf-8")


def create_text_message_event(
    user_id: str = "U1234567890",
    text: str = "Hello",
    reply_token: str = "reply_token_123",
) -> dict:
    """Create a LINE text message event payload."""
    return {
        "destination": "U1234567890",
        "events": [
            {
                "type": "message",
                "message": {
                    "type": "text",
                    "id": "msg_123",
                    "text": text,
                },
                "timestamp": 1625000000000,
                "source": {
                    "type": "user",
                    "userId": user_id,
                },
                "replyToken": reply_token,
                "mode": "active",
            }
        ],
    }


def create_follow_event(user_id: str = "U1234567890") -> dict:
    """Create a LINE follow event payload."""
    return {
        "destination": "U1234567890",
        "events": [
            {
                "type": "follow",
                "timestamp": 1625000000000,
                "source": {
                    "type": "user",
                    "userId": user_id,
                },
                "replyToken": "reply_token_123",
                "mode": "active",
            }
        ],
    }


def create_unfollow_event(user_id: str = "U1234567890") -> dict:
    """Create a LINE unfollow event payload."""
    return {
        "destination": "U1234567890",
        "events": [
            {
                "type": "unfollow",
                "timestamp": 1625000000000,
                "source": {
                    "type": "user",
                    "userId": user_id,
                },
                "mode": "active",
            }
        ],
    }


def create_postback_event(
    user_id: str = "U1234567890",
    data: str = "action=test",
) -> dict:
    """Create a LINE postback event payload."""
    return {
        "destination": "U1234567890",
        "events": [
            {
                "type": "postback",
                "timestamp": 1625000000000,
                "source": {
                    "type": "user",
                    "userId": user_id,
                },
                "replyToken": "reply_token_123",
                "postback": {"data": data},
                "mode": "active",
            }
        ],
    }


class TestWebhookSignatureVerification:
    """Tests for webhook signature verification."""

    @pytest.mark.asyncio
    async def test_valid_signature(self, client):
        """Test that valid signature is accepted."""
        body = json.dumps(create_text_message_event()).encode("utf-8")
        signature = create_line_signature(body, settings.line_channel_secret)

        with patch("app.api.webhook.line_service") as mock_line:
            mock_line.verify_signature.return_value = True
            mock_line.parse_events.return_value = []

            response = await client.post(
                "/webhook",
                content=body,
                headers={"X-Line-Signature": signature},
            )

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_invalid_signature(self, client):
        """Test that invalid signature returns 401."""
        body = json.dumps(create_text_message_event()).encode("utf-8")

        with patch("app.api.webhook.line_service") as mock_line:
            mock_line.verify_signature.return_value = False

            response = await client.post(
                "/webhook",
                content=body,
                headers={"X-Line-Signature": "invalid_signature"},
            )

        assert response.status_code == 401
        assert "Invalid signature" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_missing_signature_header(self, client):
        """Test that missing signature header returns 422."""
        body = json.dumps(create_text_message_event()).encode("utf-8")

        response = await client.post(
            "/webhook",
            content=body,
        )

        assert response.status_code == 422


class TestWebhookEventProcessing:
    """Tests for webhook event processing pipeline."""

    @pytest.mark.asyncio
    async def test_events_dispatched(self, client):
        """Test that parsed events are dispatched."""
        body = json.dumps(create_text_message_event()).encode("utf-8")
        signature = create_line_signature(body, settings.line_channel_secret)

        with patch("app.api.webhook.line_service") as mock_line, patch(
            "app.api.webhook.dispatch_event", new_callable=AsyncMock
        ) as mock_dispatch:

            mock_line.verify_signature.return_value = True
            mock_event = MagicMock()
            mock_line.parse_events.return_value = [mock_event]

            response = await client.post(
                "/webhook",
                content=body,
                headers={"X-Line-Signature": signature},
            )

        assert response.status_code == 200
        mock_dispatch.assert_called_once()

    @pytest.mark.asyncio
    async def test_multiple_events_all_dispatched(self, client):
        """Test that all events in a batch are dispatched."""
        body = json.dumps(create_text_message_event()).encode("utf-8")
        signature = create_line_signature(body, settings.line_channel_secret)

        with patch("app.api.webhook.line_service") as mock_line, patch(
            "app.api.webhook.dispatch_event", new_callable=AsyncMock
        ) as mock_dispatch:

            mock_line.verify_signature.return_value = True
            mock_line.parse_events.return_value = [
                MagicMock(),
                MagicMock(),
                MagicMock(),
            ]

            response = await client.post(
                "/webhook",
                content=body,
                headers={"X-Line-Signature": signature},
            )

        assert response.status_code == 200
        assert mock_dispatch.call_count == 3


class TestEchoHandlerUnit:
    """Unit tests for echo handler functions."""

    @pytest.mark.asyncio
    async def test_handle_text_message_echoes(self):
        """Test that handle_text_message echoes the text back."""
        from app.examples.echo_handler import handle_text_message

        mock_event = MagicMock()
        mock_event.source.user_id = "U1234567890"
        mock_event.message.text = "Hello bot"
        mock_event.message.id = "msg_123"
        mock_event.reply_token = "token"

        mock_logger = MagicMock()
        mock_logger.log_incoming = AsyncMock()
        mock_logger.log_outgoing = AsyncMock()

        with patch("app.examples.echo_handler.line_service") as mock_line:
            mock_line.reply_message = AsyncMock()
            mock_line.create_text_message.return_value = MagicMock()

            await handle_text_message(mock_event, mock_logger)

            mock_line.reply_message.assert_called_once()
            # Verify the reply contains the echoed text
            args = mock_line.create_text_message.call_args
            assert "Hello bot" in args[0][0]

    @pytest.mark.asyncio
    async def test_handle_follow_sends_welcome(self):
        """Test that handle_follow sends a welcome message."""
        from app.examples.echo_handler import handle_follow

        mock_event = MagicMock()
        mock_event.source.user_id = "U1234567890"
        mock_event.reply_token = "token"

        mock_logger = MagicMock()
        mock_logger.log_outgoing = AsyncMock()

        with patch("app.examples.echo_handler.line_service") as mock_line:
            mock_line.reply_message = AsyncMock()
            mock_line.create_text_message.return_value = MagicMock()

            await handle_follow(mock_event, mock_logger)

            mock_line.reply_message.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_unfollow_no_error(self):
        """Test that handle_unfollow runs without error."""
        from app.examples.echo_handler import handle_unfollow

        mock_event = MagicMock()
        mock_event.source.user_id = "U1234567890"

        mock_logger = MagicMock()

        # Should not raise
        await handle_unfollow(mock_event, mock_logger)

    @pytest.mark.asyncio
    async def test_handle_postback_acknowledges(self):
        """Test that handle_postback acknowledges the postback."""
        from app.examples.echo_handler import handle_postback

        mock_event = MagicMock()
        mock_event.source.user_id = "U1234567890"
        mock_event.reply_token = "token"
        mock_event.postback.data = "action=help"

        mock_logger = MagicMock()
        mock_logger.log_outgoing = AsyncMock()

        with patch("app.examples.echo_handler.line_service") as mock_line:
            mock_line.reply_message = AsyncMock()
            mock_line.create_text_message.return_value = MagicMock()

            await handle_postback(mock_event, mock_logger)

            mock_line.reply_message.assert_called_once()


class TestWebhookErrorHandling:
    """Tests for error handling in webhook."""

    @pytest.mark.asyncio
    async def test_event_processing_error_doesnt_fail_webhook(self, client):
        """Test that event processing errors don't fail the webhook."""
        body = json.dumps(create_text_message_event()).encode("utf-8")
        signature = create_line_signature(body, settings.line_channel_secret)

        with patch("app.api.webhook.line_service") as mock_line, patch(
            "app.api.webhook.dispatch_event"
        ) as mock_dispatch:

            mock_line.verify_signature.return_value = True
            mock_line.parse_events.return_value = [MagicMock()]

            mock_dispatch.side_effect = Exception("Processing error")

            response = await client.post(
                "/webhook",
                content=body,
                headers={"X-Line-Signature": signature},
            )

        # Should still return 200 to avoid LINE retries
        assert response.status_code == 200
