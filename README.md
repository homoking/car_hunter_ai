# Car Hunter AI

Monitors Iranian car marketplaces for undervalued vehicles and sends Telegram alerts.

## Quick Start

```bash
cp .env.example .env
# Edit .env — add your TELEGRAM_BOT_TOKEN
docker compose up
```

The API will be available at http://localhost:8000.

## Architecture

- **FastAPI** — REST API (`/vehicles`, `/opportunities`, `/stats`, `/health`)
- **Celery + Redis** — background task queue and scheduler
- **PostgreSQL + SQLAlchemy 2** — persistent storage
- **Playwright** — headless browser scraper (Bama)
- **Telegram Bot API** — alert delivery

## Background Tasks

| Task | Schedule |
|------|----------|
| `scrape_bama_task` | Every 15 minutes |
| `calculate_market_average_task` | Every hour |
| `detect_opportunities_task` | Every hour |
| `send_telegram_alerts_task` | Every minute |

## Opportunity Detection

A listing is flagged as **UNDERVALUED** when:
```
listing_price <= market_average * 0.9
```

## Adding a New Data Source

Create `app/providers/divar.py` implementing `BaseProvider.fetch_listings()`,
then add a new Celery task that calls it.

## Running Tests

```bash
pip install -r requirements.txt
pytest
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/vehicles` | Paginated listings |
| GET | `/vehicles/{id}` | Single vehicle |
| GET | `/opportunities` | Undervalued vehicles |
| GET | `/stats` | System statistics |
