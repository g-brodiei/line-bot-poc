"""
Quick Reply examples.

Quick Reply buttons appear at the bottom of the chat as dismissible chips.
They disappear after the user taps one.

LINE docs:
  https://developers.line.biz/en/docs/messaging-api/using-quick-reply/
"""

from linebot.v3.messaging import (
    DatetimePickerAction,
    LocationAction,
    MessageAction,
    PostbackAction,
    QuickReply,
    QuickReplyItem,
    TextMessage,
)


def create_text_quick_replies(
    prompt: str,
    options: list[str],
) -> TextMessage:
    """
    Text message with quick reply chips that send text messages.

    Args:
        prompt: The text message shown to the user
        options: List of option strings (each becomes a chip)
    """
    items = [
        QuickReplyItem(action=MessageAction(label=opt, text=opt)) for opt in options
    ]
    return TextMessage(
        text=prompt,
        quickReply=QuickReply(items=items),
    )


def create_postback_quick_replies(
    prompt: str,
    options: list[dict[str, str]],
) -> TextMessage:
    """
    Text message with quick reply chips that send postback data.

    Args:
        prompt: The text message shown to the user
        options: List of dicts with "label" and "data" keys
    """
    items = [
        QuickReplyItem(action=PostbackAction(label=opt["label"], data=opt["data"]))
        for opt in options
    ]
    return TextMessage(
        text=prompt,
        quickReply=QuickReply(items=items),
    )


def create_datetime_picker(
    prompt: str,
    data: str,
    mode: str = "datetime",
) -> TextMessage:
    """
    Text message with a datetime picker quick reply.

    Args:
        prompt: The text message shown to the user
        data: Postback data prefix (the selected datetime is appended)
        mode: "date", "time", or "datetime"
    """
    items = [
        QuickReplyItem(
            action=DatetimePickerAction(
                label="Pick date/time",
                data=data,
                mode=mode,
            )
        )
    ]
    return TextMessage(
        text=prompt,
        quickReply=QuickReply(items=items),
    )


def create_location_request(prompt: str) -> TextMessage:
    """
    Text message with a location-sharing quick reply.

    Args:
        prompt: The text message shown to the user
    """
    items = [QuickReplyItem(action=LocationAction(label="Share location"))]
    return TextMessage(
        text=prompt,
        quickReply=QuickReply(items=items),
    )
