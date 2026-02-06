# LINE Bot PoC

A clean, extensible LINE Bot base project built with FastAPI and the LINE Bot SDK v3. Clone this repo and build your own LINE bot on top of it.

## Features

- **LINE Bot SDK v3** -- webhook signature verification, event parsing, message replies
- **Echo bot** out of the box -- send any text and it echoes back
- **Rich examples** -- Flex Messages, Quick Replies, Template Messages, ImageMap, Rich Menu
- **Optional database** -- PostgreSQL message logging via SQLAlchemy + Alembic (disabled by default)
- **Async everywhere** -- FastAPI, async SQLAlchemy, async LINE API calls
- **Developer-friendly** -- Docker Compose, hot reload, ngrok tunnel scripts, pytest suite

## Quick Start

### Prerequisites

- Python 3.10+
- [LINE Messaging API channel](https://developers.line.biz/console/) credentials
- [Docker](https://www.docker.com/products/docker-desktop/) (optional, for PostgreSQL)
- [ngrok](https://ngrok.com/download) (optional, for local webhook testing)

### 1. Clone and set up

```bash
git clone <repo-url>
cd line-bot-poc

# Create virtualenv, install dependencies, generate .env
./scripts/dev-setup.sh
```

### 2. Add your LINE credentials

Edit `.env` and fill in the three LINE values:

```
LINE_CHANNEL_ID=your_channel_id
LINE_CHANNEL_SECRET=your_channel_secret
LINE_CHANNEL_ACCESS_TOKEN=your_channel_access_token
```

### 3. Run the bot

```bash
# Without database (echo bot only)
source .venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Or with Docker (includes PostgreSQL for message logging):

```bash
./scripts/dev-start.sh
```

### 4. Expose your local server to LINE

```bash
./scripts/dev-ngrok.sh
```

Then set the webhook URL in the [LINE Developers Console](https://developers.line.biz/console/) to:

```
https://YOUR_NGROK_URL/webhook
```

Enable "Use webhook" and disable "Auto-reply messages".

## Project Structure

```
line-bot-poc/
├── app/
│   ├── api/
│   │   ├── health.py           # Health check endpoint
│   │   └── webhook.py          # LINE webhook + event dispatcher
│   ├── db/
│   │   ├── migrations/         # Alembic migrations
│   │   └── session.py          # Async session (conditional)
│   ├── examples/
│   │   ├── echo_handler.py     # Default message handlers
│   │   ├── flex_message.py     # Flex Message builders
│   │   ├── quick_reply.py      # Quick Reply builders
│   │   ├── template_message.py # Template Message builders
│   │   ├── rich_menu_handler.py# Rich Menu creation
│   │   └── image_map.py        # ImageMap builder
│   ├── models/
│   │   └── message.py          # MessageLog model
│   ├── schemas/                # Pydantic schemas
│   ├── services/
│   │   ├── line_service.py     # LINE API wrapper
│   │   └── message_logger.py   # Optional DB logger
│   ├── config.py               # Settings (env vars)
│   └── main.py                 # FastAPI app
├── scripts/
│   ├── dev-setup.sh            # One-time setup
│   ├── dev-start.sh            # Start Docker + app
│   ├── dev-stop.sh             # Stop Docker services
│   └── dev-ngrok.sh            # ngrok tunnel
├── tests/                      # pytest test suite
├── docker-compose.dev.yml      # PostgreSQL for dev
├── requirements.txt            # Production deps
└── requirements-dev.txt        # Dev/test deps
```

## Examples

The `app/examples/` module contains ready-to-use LINE feature implementations. Each file is self-contained with docstrings and LINE documentation links.

### Echo Handler (`echo_handler.py`)

The default handler loaded by the webhook dispatcher. Handles text messages (echo), follow (welcome), unfollow (log), and postback (acknowledge) events. Replace these functions with your own logic.

### Flex Messages (`flex_message.py`)

Build rich, responsive card layouts:

- `create_info_card()` -- simple title + body + button card
- `create_product_card()` -- product card with image, price, and link
- `create_receipt()` -- receipt layout with line items and total
- `create_menu()` -- button menu for navigation

### Quick Replies (`quick_reply.py`)

Add quick-tap options below messages:

- `create_text_quick_replies()` -- text-based choices
- `create_postback_quick_replies()` -- postback data choices
- `create_datetime_picker()` -- date/time selection
- `create_location_request()` -- location sharing

### Template Messages (`template_message.py`)

Classic structured message templates:

- `create_buttons_template()` -- image + text + action buttons
- `create_confirm_template()` -- yes/no confirmation dialog
- `create_carousel()` -- horizontally scrollable cards

### Rich Menu (`rich_menu_handler.py`)

Programmatic rich menu creation:

- `create_example_rich_menu()` -- create and upload a rich menu
- `set_default_rich_menu()` -- set as default for all users

### ImageMap (`image_map.py`)

Tappable image regions:

- `create_imagemap()` -- image with clickable areas (URI or message actions)

## Database

The database is **optional**. By default, the bot runs without any database -- it simply echoes messages.

### Enable message logging

1. Start PostgreSQL:
   ```bash
   docker compose -f docker-compose.dev.yml up -d
   ```

2. Set `DATABASE_URL` in `.env`:
   ```
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5433/line_bot_poc
   ```

3. Run migrations:
   ```bash
   alembic upgrade head
   ```

All incoming and outgoing messages will now be logged to the `message_logs` table.

### Disable message logging

Remove or comment out `DATABASE_URL` in `.env`. The `MessageLogger` becomes a no-op automatically.

## Extending This Project

### Add custom message handling

Edit `app/examples/echo_handler.py` or create a new handler module and update the imports in `app/api/webhook.py`:

```python
# app/api/webhook.py
from app.my_handlers import handle_text_message  # your custom handler
```

### Add new models

1. Create a model in `app/models/`
2. Import it in `app/models/__init__.py`
3. Generate a migration: `alembic revision --autogenerate -m "add my_table"`
4. Apply: `alembic upgrade head`

### Add new API routes

1. Create a router in `app/api/`
2. Include it in `app/main.py`: `app.include_router(my_router)`

## Development

```bash
# Run tests
pytest

# Run tests with coverage
pytest --cov=app

# Lint
ruff check app tests

# Format
black app tests

# Type check
mypy app
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `LINE_CHANNEL_ID` | Yes | | LINE Messaging API channel ID |
| `LINE_CHANNEL_SECRET` | Yes | | LINE Messaging API channel secret |
| `LINE_CHANNEL_ACCESS_TOKEN` | Yes | | LINE Messaging API access token |
| `DATABASE_URL` | No | | PostgreSQL connection string (enables message logging) |
| `ENVIRONMENT` | No | `development` | `development`, `staging`, or `production` |
| `DEBUG` | No | `false` | Enable debug logging |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | App info |
| `/health` | GET | Health check |
| `/webhook` | POST | LINE webhook |
| `/docs` | GET | Swagger UI (development only) |

## License

MIT
