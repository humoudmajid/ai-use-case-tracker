# Notes

## What I built

Added a `/stats` route showing total time saved across all use cases and a breakdown
by AI tool — count and total time saved, ordered by most impactful tool first.

## Approach

Kept the same patterns as the existing code where possible, but separated the stats
logic into three layers:

- `repositories/stats_repository.py` — runs the SQL aggregation
- `services/stats_service.py` — formats the response
- `routers/stats.py` — registers the endpoint

One endpoint returns everything the stats page needs. Aggregation happens in SQL not in Python.

## Things I noticed and fixed

**`time_saved_minutes` stored as TEXT** — spotted this in `db.py`. Any aggregation on
it would be unreliable. Added `CAST(... AS INTEGER)` in the stats query, cast to `int`
on insert going forward, and added a migration to fix existing rows.

**Missing 404 on `GET /api/usecases/{id}`** — the existing handler called `dict(None)`
on a missing ID which would crash. Added a null check and return 404.

## What I'd do next

- Validate `time_saved_minutes` on the frontend — currently accepts negative numbers
- Add a date filter — `?since=7d` to scope stats to a time window
- The bulk `DELETE /api/usecases` with no confirmation is risky — would scope or remove it