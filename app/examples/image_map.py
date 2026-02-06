"""
ImageMap message example.

An ImageMap is an image with tappable regions, each linked to a URL or
postback action. Useful for visual menus and interactive maps.

LINE docs:
  https://developers.line.biz/en/docs/messaging-api/message-types/#imagemap-messages
"""

from linebot.v3.messaging import (
    ImagemapArea,
    ImagemapBaseSize,
    ImagemapMessage,
    MessageImagemapAction,
    URIImagemapAction,
)


def create_imagemap(
    base_url: str,
    alt_text: str,
    areas: list[dict],
) -> ImagemapMessage:
    """
    Create an ImageMap message with tappable regions.

    The LINE platform fetches multiple image sizes from base_url:
      {base_url}/240, {base_url}/300, {base_url}/460, etc.
    Host all size variants at those paths.

    Args:
        base_url: Base URL for image resources (HTTPS, no trailing slash)
        alt_text: Accessibility text shown in notifications
        areas: List of dicts, each with:
            - x, y, width, height (int): Tap region in pixels
            - type: "uri" or "message"
            - value: URL string or message text
    """
    actions = []
    for area in areas:
        bounds = ImagemapArea(
            x=area["x"],
            y=area["y"],
            width=area["width"],
            height=area["height"],
        )
        if area["type"] == "uri":
            actions.append(
                URIImagemapAction(
                    link_uri=area["value"],
                    area=bounds,
                )
            )
        else:
            actions.append(
                MessageImagemapAction(
                    text=area["value"],
                    area=bounds,
                )
            )

    return ImagemapMessage(
        base_url=base_url,
        alt_text=alt_text,
        base_size=ImagemapBaseSize(width=1040, height=1040),
        actions=actions,
    )
