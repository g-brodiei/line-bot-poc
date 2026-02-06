"""Pydantic schemas for LINE webhook events."""

from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field


class LineSource(BaseModel):
    """Source of a LINE event (user, group, or room)."""

    type: Literal["user", "group", "room"]
    user_id: str | None = Field(None, alias="userId")
    group_id: str | None = Field(None, alias="groupId")
    room_id: str | None = Field(None, alias="roomId")


class LineTextMessage(BaseModel):
    """LINE text message content."""

    id: str
    type: Literal["text"]
    text: str
    quote_token: str | None = Field(None, alias="quoteToken")


class LineImageMessage(BaseModel):
    """LINE image message content."""

    id: str
    type: Literal["image"]
    content_provider: dict | None = Field(None, alias="contentProvider")


class LineStickerMessage(BaseModel):
    """LINE sticker message content."""

    id: str
    type: Literal["sticker"]
    package_id: str = Field(alias="packageId")
    sticker_id: str = Field(alias="stickerId")


class LineLocationMessage(BaseModel):
    """LINE location message content."""

    id: str
    type: Literal["location"]
    title: str | None = None
    address: str | None = None
    latitude: float
    longitude: float


class LineAudioMessage(BaseModel):
    """LINE audio message content."""

    id: str
    type: Literal["audio"]
    duration: int | None = None
    content_provider: dict | None = Field(None, alias="contentProvider")


class LineVideoMessage(BaseModel):
    """LINE video message content."""

    id: str
    type: Literal["video"]
    duration: int | None = None
    content_provider: dict | None = Field(None, alias="contentProvider")


class LineFileMessage(BaseModel):
    """LINE file message content."""

    id: str
    type: Literal["file"]
    file_name: str = Field(alias="fileName")
    file_size: int = Field(alias="fileSize")


# Union of all message types
LineMessage = Annotated[
    Union[
        LineTextMessage,
        LineImageMessage,
        LineStickerMessage,
        LineLocationMessage,
        LineAudioMessage,
        LineVideoMessage,
        LineFileMessage,
    ],
    Field(discriminator="type"),
]


class LineMessageEvent(BaseModel):
    """LINE message event (user sends a message)."""

    type: Literal["message"]
    reply_token: str = Field(alias="replyToken")
    timestamp: int  # Unix timestamp in milliseconds
    source: LineSource
    message: LineMessage
    webhook_event_id: str | None = Field(None, alias="webhookEventId")
    delivery_context: dict | None = Field(None, alias="deliveryContext")
    mode: str | None = None


class LineFollowEvent(BaseModel):
    """LINE follow event (user adds bot as friend)."""

    type: Literal["follow"]
    reply_token: str = Field(alias="replyToken")
    timestamp: int
    source: LineSource
    webhook_event_id: str | None = Field(None, alias="webhookEventId")
    mode: str | None = None


class LineUnfollowEvent(BaseModel):
    """LINE unfollow event (user blocks bot)."""

    type: Literal["unfollow"]
    timestamp: int
    source: LineSource
    webhook_event_id: str | None = Field(None, alias="webhookEventId")
    mode: str | None = None


class LinePostbackEvent(BaseModel):
    """LINE postback event (user clicks a button)."""

    type: Literal["postback"]
    reply_token: str = Field(alias="replyToken")
    timestamp: int
    source: LineSource
    postback: dict
    webhook_event_id: str | None = Field(None, alias="webhookEventId")
    mode: str | None = None


# Union of all event types
LineEvent = Annotated[
    Union[
        LineMessageEvent,
        LineFollowEvent,
        LineUnfollowEvent,
        LinePostbackEvent,
    ],
    Field(discriminator="type"),
]


class LineWebhookBody(BaseModel):
    """Request body from LINE webhook."""

    destination: str
    events: list[LineEvent]

    class Config:
        populate_by_name = True
