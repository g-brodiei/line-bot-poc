"""
Flex Message examples.

Flex Messages let you build rich, custom layouts using a JSON-based structure.
Each function returns a FlexMessage object ready to send via line_service.

LINE Flex Message docs:
  https://developers.line.biz/en/docs/messaging-api/using-flex-messages/
Flex Message Simulator:
  https://developers.line.biz/flex-simulator/
"""

from linebot.v3.messaging import (
    FlexBox,
    FlexBubble,
    FlexButton,
    FlexImage,
    FlexMessage,
    FlexSeparator,
    FlexText,
    PostbackAction,
    URIAction,
)


def create_info_card(
    title: str,
    subtitle: str,
    body: str,
    button_label: str,
    button_data: str,
) -> FlexMessage:
    """
    Simple info card with a title, subtitle, body text, and one postback button.

    Args:
        title: Bold header text
        subtitle: Smaller text below the title
        body: Main body text
        button_label: Text shown on the button
        button_data: Postback data sent when the button is tapped
    """
    bubble = FlexBubble(
        header=FlexBox(
            layout="vertical",
            contents=[
                FlexText(text=title, weight="bold", size="xl"),
                FlexText(text=subtitle, size="sm", color="#999999"),
            ],
        ),
        body=FlexBox(
            layout="vertical",
            contents=[
                FlexText(text=body, wrap=True, size="md"),
            ],
        ),
        footer=FlexBox(
            layout="vertical",
            contents=[
                FlexButton(
                    action=PostbackAction(label=button_label, data=button_data),
                    style="primary",
                ),
            ],
        ),
    )
    return FlexMessage(altText=title, contents=bubble)


def create_product_card(
    title: str,
    price: str,
    image_url: str,
    description: str,
    action_url: str,
) -> FlexMessage:
    """
    Product card with hero image, price, description, and a link button.

    Args:
        title: Product name
        price: Display price (e.g. "$29.99")
        image_url: URL of the product image (HTTPS required)
        description: Short product description
        action_url: URL opened when the button is tapped
    """
    bubble = FlexBubble(
        hero=FlexImage(
            url=image_url,
            size="full",
            aspect_ratio="20:13",
            aspect_mode="cover",
        ),
        body=FlexBox(
            layout="vertical",
            contents=[
                FlexText(text=title, weight="bold", size="xl"),
                FlexText(text=price, size="lg", color="#1DB446", margin="md"),
                FlexText(
                    text=description,
                    wrap=True,
                    size="sm",
                    color="#666666",
                    margin="md",
                ),
            ],
        ),
        footer=FlexBox(
            layout="vertical",
            contents=[
                FlexButton(
                    action=URIAction(label="View Details", uri=action_url),
                    style="primary",
                ),
            ],
        ),
    )
    return FlexMessage(altText=title, contents=bubble)


def create_receipt(
    order_id: str,
    items: list[dict[str, str]],
    total: str,
) -> FlexMessage:
    """
    Receipt layout showing line items and a total.

    Args:
        order_id: Order identifier
        items: List of dicts with "name" and "price" keys
        total: Total amount string (e.g. "$59.99")
    """
    item_rows: list = []
    for item in items:
        item_rows.append(
            FlexBox(
                layout="horizontal",
                contents=[
                    FlexText(text=item["name"], size="sm", flex=3),
                    FlexText(text=item["price"], size="sm", align="end", flex=1),
                ],
            )
        )

    bubble = FlexBubble(
        body=FlexBox(
            layout="vertical",
            contents=[
                FlexText(text="Receipt", weight="bold", size="xl"),
                FlexText(
                    text=f"Order #{order_id}", size="xs", color="#999999", margin="md"
                ),
                FlexSeparator(margin="lg"),
                *item_rows,
                FlexSeparator(margin="lg"),
                FlexBox(
                    layout="horizontal",
                    contents=[
                        FlexText(text="Total", weight="bold", size="md", flex=3),
                        FlexText(
                            text=total, weight="bold", size="md", align="end", flex=1
                        ),
                    ],
                    margin="lg",
                ),
            ],
        ),
    )
    return FlexMessage(altText=f"Receipt #{order_id}", contents=bubble)


def create_menu(
    title: str,
    items: list[dict[str, str]],
) -> FlexMessage:
    """
    Button menu with multiple postback actions.

    Args:
        title: Menu header text
        items: List of dicts with "label" and "data" keys
    """
    buttons: list = []
    for item in items:
        buttons.append(
            FlexButton(
                action=PostbackAction(label=item["label"], data=item["data"]),
                style="primary",
                margin="sm",
            )
        )

    bubble = FlexBubble(
        body=FlexBox(
            layout="vertical",
            contents=[
                FlexText(text=title, weight="bold", size="lg"),
            ],
        ),
        footer=FlexBox(
            layout="vertical",
            spacing="sm",
            contents=buttons,
        ),
    )
    return FlexMessage(altText=title, contents=bubble)
