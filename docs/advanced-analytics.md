# CogniStream Advanced Analytics (Mid-review build)

## Synthetic demo data

Generate a reproducible 30-day sample across five developer IDs:

```powershell
python -m src.processing.generate_demo_dataset
python -m src.processing.activity_merger
```

This writes `data/raw/github_activity.json`, `data/raw/slack_activity.json`, and `data/processed/unified_activity.json`. It replaces the local synthetic JSON snapshots. It does not access real GitHub or Slack accounts.

## Load into ClickHouse

Set `CLICKHOUSE_PASSWORD` in the same PowerShell session used to run the loader, then:

```powershell
python -m src.database.clickhouse_loader
```

The loader truncates `developer_activity` before inserting the unified demo snapshot. This makes repeated demo loads idempotent, but **it replaces all rows in that table**. Do not use this loader against a table containing production or real user data.

## New API endpoints

- `GET /api/analytics/daily?days=30` — daily GitHub/Slack totals and active developers.
- `GET /api/analytics/hourly` — Slack event types by UTC hour.
- `GET /api/analytics/bursts?window_minutes=30&minimum_events=3` — concentrated Slack windows by developer.
- `GET /api/analytics/developer-detail?developer_id=DEV001` — source and event-type breakdown for a developer.

A communication burst is a candidate interruption window only. It does not prove a cognitive interruption, context switch, or productivity loss. Event timestamps are interpreted in UTC.

## Frontend

The Overview page now includes a daily activity trend, hourly Slack distribution, and a table of candidate communication bursts. Start the existing FastAPI and Vite services as before.
