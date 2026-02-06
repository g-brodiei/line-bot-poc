"""Tests for example modules."""

from linebot.v3.messaging import (
    FlexMessage,
    ImagemapMessage,
    TemplateMessage,
    TextMessage,
)


class TestFlexMessages:
    """Test that Flex Message builders return valid objects."""

    def test_info_card(self):
        from app.examples.flex_message import create_info_card

        msg = create_info_card(
            title="Test Card",
            subtitle="Subtitle",
            body="This is the body text.",
            button_label="Click me",
            button_data="action=click",
        )
        assert isinstance(msg, FlexMessage)
        assert msg.alt_text == "Test Card"

    def test_product_card(self):
        from app.examples.flex_message import create_product_card

        msg = create_product_card(
            title="Widget",
            price="$9.99",
            image_url="https://example.com/image.jpg",
            description="A nice widget.",
            action_url="https://example.com/product",
        )
        assert isinstance(msg, FlexMessage)
        assert msg.alt_text == "Widget"

    def test_receipt(self):
        from app.examples.flex_message import create_receipt

        msg = create_receipt(
            order_id="12345",
            items=[
                {"name": "Item A", "price": "$10.00"},
                {"name": "Item B", "price": "$5.00"},
            ],
            total="$15.00",
        )
        assert isinstance(msg, FlexMessage)
        assert "12345" in msg.alt_text

    def test_menu(self):
        from app.examples.flex_message import create_menu

        msg = create_menu(
            title="Main Menu",
            items=[
                {"label": "Option A", "data": "action=a"},
                {"label": "Option B", "data": "action=b"},
            ],
        )
        assert isinstance(msg, FlexMessage)
        assert msg.alt_text == "Main Menu"


class TestQuickReplies:
    """Test that Quick Reply builders return valid objects."""

    def test_text_quick_replies(self):
        from app.examples.quick_reply import create_text_quick_replies

        msg = create_text_quick_replies(
            prompt="Choose one:",
            options=["A", "B", "C"],
        )
        assert isinstance(msg, TextMessage)
        assert msg.quick_reply is not None
        assert len(msg.quick_reply.items) == 3

    def test_postback_quick_replies(self):
        from app.examples.quick_reply import create_postback_quick_replies

        msg = create_postback_quick_replies(
            prompt="Pick:",
            options=[
                {"label": "Yes", "data": "action=yes"},
                {"label": "No", "data": "action=no"},
            ],
        )
        assert isinstance(msg, TextMessage)
        assert msg.quick_reply is not None
        assert len(msg.quick_reply.items) == 2

    def test_datetime_picker(self):
        from app.examples.quick_reply import create_datetime_picker

        msg = create_datetime_picker(
            prompt="When?",
            data="schedule",
            mode="datetime",
        )
        assert isinstance(msg, TextMessage)
        assert msg.quick_reply is not None
        assert len(msg.quick_reply.items) == 1

    def test_location_request(self):
        from app.examples.quick_reply import create_location_request

        msg = create_location_request(prompt="Where are you?")
        assert isinstance(msg, TextMessage)
        assert msg.quick_reply is not None
        assert len(msg.quick_reply.items) == 1


class TestTemplateMessages:
    """Test that Template Message builders return valid objects."""

    def test_buttons_template(self):
        from app.examples.template_message import create_buttons_template

        msg = create_buttons_template(
            title="Options",
            text="Choose an action",
            image_url=None,
            actions=[
                {"label": "Action 1", "data": "a=1"},
                {"label": "Action 2", "data": "a=2"},
            ],
        )
        assert isinstance(msg, TemplateMessage)
        assert msg.alt_text == "Options"

    def test_confirm_template(self):
        from app.examples.template_message import create_confirm_template

        msg = create_confirm_template(
            text="Are you sure?",
            yes_label="OK",
            no_label="Cancel",
        )
        assert isinstance(msg, TemplateMessage)
        assert msg.alt_text == "Are you sure?"

    def test_carousel(self):
        from app.examples.template_message import create_carousel

        msg = create_carousel(
            columns=[
                {
                    "title": "Card 1",
                    "text": "Description 1",
                    "image_url": None,
                    "actions": [{"label": "View", "url": "https://example.com"}],
                },
                {
                    "title": "Card 2",
                    "text": "Description 2",
                    "image_url": None,
                    "actions": [{"label": "Select", "data": "card=2"}],
                },
            ]
        )
        assert isinstance(msg, TemplateMessage)
        assert msg.alt_text == "Card 1"


class TestImageMap:
    """Test ImageMap builder."""

    def test_create_imagemap(self):
        from app.examples.image_map import create_imagemap

        msg = create_imagemap(
            base_url="https://example.com/images/map",
            alt_text="Tap to explore",
            areas=[
                {
                    "x": 0,
                    "y": 0,
                    "width": 520,
                    "height": 520,
                    "type": "uri",
                    "value": "https://example.com",
                },
                {
                    "x": 520,
                    "y": 0,
                    "width": 520,
                    "height": 520,
                    "type": "message",
                    "value": "Hello",
                },
            ],
        )
        assert isinstance(msg, ImagemapMessage)
        assert len(msg.actions) == 2
