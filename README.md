# Cronbot — Minimal Reminder Scheduler

Cronbot is a **minimal, reminder‑only cron scheduler** written in Python.

It is intentionally small, explicit, and honest:
- No script execution
- No batch jobs
- No background polling loops
- No database dependency

Cronbot focuses on **one job** only:

> ⏰ *Trigger reminders at the right time.*

---

## Design Philosophy

Cronbot follows a strict separation of concerns:

```
main.py      → WHAT happens (reminder output)
service.py   → WHEN it happens (scheduling engine)
types.py     → Data models
jobs.json    → User configuration
```

If a feature is not used by `main.py`, it does not exist in the service.

This keeps the system:
- predictable
- easy to reason about
- safe to extend later

---

## Supported Schedule Types

Cronbot supports three scheduling modes:

### 1. Every (interval‑based)

```json
"schedule": {
  "kind": "every",
  "everyMs": 3600000
}
```

Runs every N milliseconds.

---

### 2. At (one‑time, timezone aware)

```json
"schedule": {
  "kind": "at",
  "at": "2026-02-20 10:00",
  "tz": "Asia/Karachi"
}
```

Before startup, `main.py` normalizes `at` → `atMs` automatically.

---

### 3. Cron (expression‑based)

```json
"schedule": {
  "kind": "cron",
  "expr": "0 9 * * *",
  "tz": "Europe/Madrid"
}
```

Uses standard cron expressions with timezone support.

---

## Job Configuration (`jobs.json`)

User‑editable configuration:

```json
{
  "version": 1,
  "jobs": [
    {
      "id": "water-reminder",
      "name": "Drink Water",
      "schedule": {
        "kind": "every",
        "everyMs": 5000
      },
      "payload": {
        "message": "Time to drink water 💧"
      }
    }
  ]
}
```

### Notes
- `state` fields are runtime‑managed
- Users should not edit execution state manually

---

## How It Works

1. `main.py` loads and normalizes `jobs.json`
2. `CronService` computes the next run time
3. The scheduler sleeps until the next event
4. When due, it triggers `on_job(job)`
5. State is updated and persisted

No polling. No guessing. No side effects.

---

## Example `main.py`

```python
async def on_job(job):
    print(f"[REMINDER] {job.name}: {job.payload.message}")
```

Cronbot does not interpret the payload — it only triggers it.

---

## What Cronbot Is NOT

- ❌ Not a task runner
- ❌ Not a script executor
- ❌ Not a job queue
- ❌ Not a workflow engine

Cronbot is a **time‑based reminder engine**.

---

## Why This Design

- Lower cognitive overhead
- Deterministic scheduling
- Easy future extensions (CLI, DB, notifications)
- Clean foundation for agentic systems

---

## Roadmap (Optional)

- CLI for managing jobs
- Notification backends (email, webhook)
- Database storage (SQLite / MongoDB)
- API wrapper

---

## License

MIT

