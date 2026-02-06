"""
Rich Menu example -- programmatic creation.

Rich Menus are the persistent menu shown at the bottom of the chat.
You can also create them via the LINE Official Account Manager UI.

LINE docs:
  https://developers.line.biz/en/docs/messaging-api/using-rich-menus/
"""

import logging

from linebot.v3.messaging import (
    ApiClient,
    Configuration,
    MessagingApi,
    RichMenuArea,
    RichMenuBounds,
    RichMenuRequest,
    RichMenuSize,
    PostbackAction,
    URIAction,
)

from app.config import settings

logger = logging.getLogger(__name__)


def create_example_rich_menu() -> str | None:
    """
    Create a 2-column rich menu programmatically.

    Returns the rich_menu_id on success, None on failure.

    After creating a rich menu you still need to:
    1. Upload an image: POST /v2/bot/richmenu/{richMenuId}/content
    2. Set it as default: set_default_rich_menu(rich_menu_id)

    Image requirements:
      - 2500x1686 or 2500x843 pixels
      - JPEG or PNG, max 1 MB
    """
    configuration = Configuration(access_token=settings.line_channel_access_token)

    with ApiClient(configuration) as api_client:
        api = MessagingApi(api_client)
        try:
            result = api.create_rich_menu(
                RichMenuRequest(
                    size=RichMenuSize(width=2500, height=843),
                    selected=True,
                    name="Main Menu",
                    chat_bar_text="Menu",
                    areas=[
                        RichMenuArea(
                            bounds=RichMenuBounds(x=0, y=0, width=1250, height=843),
                            action=PostbackAction(label="Help", data="action=help"),
                        ),
                        RichMenuArea(
                            bounds=RichMenuBounds(x=1250, y=0, width=1250, height=843),
                            action=URIAction(
                                label="Website",
                                uri="https://developers.line.biz/",
                            ),
                        ),
                    ],
                )
            )
            logger.info(f"Created rich menu: {result.rich_menu_id}")
            return result.rich_menu_id
        except Exception as e:
            logger.error(f"Failed to create rich menu: {e}")
            return None


def set_default_rich_menu(rich_menu_id: str) -> bool:
    """
    Set a rich menu as the default for all users.

    Args:
        rich_menu_id: The ID returned by create_example_rich_menu()

    Returns:
        True on success
    """
    configuration = Configuration(access_token=settings.line_channel_access_token)

    with ApiClient(configuration) as api_client:
        api = MessagingApi(api_client)
        try:
            api.set_default_rich_menu(rich_menu_id)
            logger.info(f"Set default rich menu: {rich_menu_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to set default rich menu: {e}")
            return False
