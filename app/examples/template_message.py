"""
Template Message examples.

Template messages are structured messages with predefined layouts.
They are simpler than Flex Messages but widely supported.

LINE docs:
  https://developers.line.biz/en/docs/messaging-api/message-types/#template-messages
"""

from linebot.v3.messaging import (
    ButtonsTemplate,
    CarouselColumn,
    CarouselTemplate,
    ConfirmTemplate,
    PostbackAction,
    TemplateMessage,
    URIAction,
)


def create_buttons_template(
    title: str,
    text: str,
    image_url: str | None,
    actions: list[dict[str, str]],
) -> TemplateMessage:
    """
    Buttons template -- an image, text, and up to 4 action buttons.

    Args:
        title: Bold title (max 40 chars)
        text: Description text (max 160 chars with image, 60 without)
        image_url: Optional hero image URL (HTTPS, max 1 MB)
        actions: List of dicts with "label" and "data" (postback) keys
    """
    template_actions = [
        PostbackAction(label=a["label"], data=a["data"]) for a in actions
    ]
    template = ButtonsTemplate(
        title=title,
        text=text,
        thumbnail_image_url=image_url,
        actions=template_actions,
    )
    return TemplateMessage(altText=title, template=template)


def create_confirm_template(
    text: str,
    yes_label: str = "Yes",
    no_label: str = "No",
    yes_data: str = "action=yes",
    no_data: str = "action=no",
) -> TemplateMessage:
    """
    Confirm template -- a yes/no dialog.

    Args:
        text: Question text (max 240 chars)
        yes_label: Label for the affirmative button
        no_label: Label for the negative button
        yes_data: Postback data for yes
        no_data: Postback data for no
    """
    template = ConfirmTemplate(
        text=text,
        actions=[
            PostbackAction(label=yes_label, data=yes_data),
            PostbackAction(label=no_label, data=no_data),
        ],
    )
    return TemplateMessage(altText=text, template=template)


def create_carousel(
    columns: list[dict],
) -> TemplateMessage:
    """
    Carousel template -- horizontally scrollable cards.

    Args:
        columns: List of dicts, each with:
            - title (str): Card title
            - text (str): Card body text
            - image_url (str | None): Optional image
            - actions (list[dict]): List of {"label", "url"} or {"label", "data"}
    """
    carousel_columns = []
    for col in columns:
        actions = []
        for a in col["actions"]:
            if "url" in a:
                actions.append(URIAction(label=a["label"], uri=a["url"]))
            else:
                actions.append(PostbackAction(label=a["label"], data=a["data"]))

        carousel_columns.append(
            CarouselColumn(
                title=col["title"],
                text=col["text"],
                thumbnail_image_url=col.get("image_url"),
                actions=actions,
            )
        )

    template = CarouselTemplate(columns=carousel_columns)
    alt_text = columns[0]["title"] if columns else "Carousel"
    return TemplateMessage(altText=alt_text, template=template)
