# Cronbot

Cronbot is a lightweight Python cron job scheduler that executes jobs defined in a JSON file. It supports cron schedules, interval-based schedules, and one-time scheduled jobs with full timezone support.

Cronbot only decides **when** a job should run. Your application decides **what** the job does.

---

## Key Concepts

- **Cronbot = WHEN** a job runs
- **Your code (`on_job`) = WHAT** happens when it runs

Cronbot:

- Loads jobs from `jobs.json`
- Computes next execution times
- Triggers jobs when due

Your application:

- Receives the job object
- Executes logic (run scripts, call APIs, send webhooks, etc.)

---

## Project Structure

```
cronbot/
  cron/
    service.py      # Scheduler logic
    types.py        # Job & schedule models

main.py             # Application entry point
jobs.json            # Job definitions
README.md            # This document
```

---

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -e .
```

### Requirements

- Python 3.10+
- croniter
- loguru
- tzdata (recommended on Windows for timezone support)

---

## jobs.json – Full Reference

### Top-level Structure

```json
{
  "version": 1,
  "jobs": []
}
```

| Field   | Type   | Description                |
| ------- | ------ | -------------------------- |
| version | number | Schema version (must be 1) |
| jobs    | array  | List of job objects        |

---

## Job Object

```json
{
  "id": "job-1",
  "name": "example-job",
  "enabled": true,
  "schedule": {},
  "payload": {},
  "state": {},
  "createdAtMs": 0,
  "updatedAtMs": 0,
  "deleteAfterRun": false
}
```

| Field          | Type    | Required | Description                           |
| -------------- | ------- | -------- | ------------------------------------- |
| id             | string  | yes      | Unique job identifier                 |
| name           | string  | yes      | Human-readable job name               |
| enabled        | boolean | no       | Enable or disable job                 |
| schedule       | object  | yes      | Defines when the job runs             |
| payload        | object  | no       | Defines what the job does             |
| state          | object  | no       | Runtime state (managed automatically) |
| createdAtMs    | number  | no       | Metadata timestamp (milliseconds)     |
| updatedAtMs    | number  | no       | Metadata timestamp (milliseconds)     |
| deleteAfterRun | boolean | no       | Remove job after one-time execution   |

---

## Schedule Object (WHEN the job runs)

```json
{
  "kind": "cron | every | at",
  "expr": null,
  "everyMs": null,
  "at": null,
  "atMs": null,
  "tz": "Asia/Karachi"
}
```

| Field   | Type   | Description                               |
| ------- | ------ | ----------------------------------------- |
| kind    | string | Schedule type: cron, every, or at         |
| expr    | string | Cron expression (only for cron)           |
| everyMs | number | Interval in milliseconds (only for every) |
| at      | string | Human-readable date (only for at)         |
| atMs    | number | Unix timestamp in ms (internal use)       |
| tz      | string | IANA timezone name                        |

---

### Schedule Type: cron

Runs a job according to a standard 5-field cron expression.

```json
{
  "kind": "cron",
  "expr": "*/5 * * * *",
  "tz": "Asia/Karachi"
}
```

Examples:

- `*/1 * * * *` → every minute
- `0 9 * * *` → every day at 09:00

---

### Schedule Type: every

Runs a job repeatedly at a fixed interval.

```json
{
  "kind": "every",
  "everyMs": 10000
}
```

Examples:

- `5000` → every 5 seconds
- `60000` → every 1 minute

---

### Schedule Type: at (One-Time Execution)

Runs a job once at a specific date and time.

**User-Friendly Input (Recommended)**

```json
{
  "kind": "at",
  "at": "2026-02-20 10:00",
  "tz": "Asia/Karachi"
}
```

**Strict Format**

| Field | Format                     |
| ----- | -------------------------- |
| at    | YYYY-MM-DD HH:MM (24-hour) |
| tz    | IANA timezone name         |

Cronbot automatically converts `at` into `atMs` internally. Users never need to calculate milliseconds.

---

## Payload Object (WHAT the job does)

```json
{
  "kind": "exec",
  "message": "C:\\CronBot\\scripts\\task.bat"
}
```

| Field   | Type   | Description                      |
| ------- | ------ | -------------------------------- |
| kind    | string | Execution type                   |
| message | string | Script path, command, or message |

### Supported Payload Types (by your application)

| kind | Meaning                    |
| ---- | -------------------------- |
| exec | Execute an external script |
| any  | Printed/logged by default  |

---

## Executing External Scripts

Cronbot does not execute scripts by itself. Script execution is handled by your application via the `on_job(job)` function.

### Example Execution Logic

```python
async def on_job(job):
    if job.payload.kind == "exec":
        subprocess.run(job.payload.message, shell=True)
```

Supported script types:

- `.py`
- `.bat`
- `.cmd`
- `.exe`

---

## State Object (Managed Automatically)

```json
{
  "nextRunAtMs": null,
  "lastRunAtMs": null,
  "lastStatus": null,
  "lastError": null
}
```

| Field       | Description                       |
| ----------- | --------------------------------- |
| nextRunAtMs | Next scheduled execution time     |
| lastRunAtMs | Last execution time               |
| lastStatus  | ok or error                       |
| lastError   | Error message if execution failed |

Do not edit these fields manually.

---

## deleteAfterRun

```json
"deleteAfterRun": true
```

Applies only to `kind: "at"` jobs.

- `true` → job is removed after execution
- `false` → job is disabled after execution

---

## Timezones

Use standard IANA timezone names, for example:

- Asia/Karachi
- UTC
- America/New_York

### Windows Note

On Windows, install timezone data:

```bash
pip install tzdata
```

---

## Full Example (One-Time Script Execution)

```json
{
  "version": 1,
  "jobs": [
    {
      "id": "once-job",
      "name": "run-script-once",
      "enabled": true,
      "schedule": {
        "kind": "at",
        "at": "2026-02-20 10:00",
        "tz": "Asia/Karachi"
      },
      "payload": {
        "kind": "exec",
        "message": "C:\\CronBot\\scripts\\do_task.bat"
      },
      "state": {
        "nextRunAtMs": null,
        "lastRunAtMs": null,
        "lastStatus": null,
        "lastError": null
      },
      "deleteAfterRun": true
    }
  ]
}
```

## Parameter Examples (How to Change Every Configurable Field)

This section shows **explicit examples** for every parameter a user may change in `jobs.json`, with correct formats and common use cases.

---

### Job Identification

```json
"id": "backup-database"
```

- Must be unique across all jobs
- Used internally to track, update, or delete jobs

```json
"name": "Daily Database Backup"
```

- Human-readable label
- Appears in logs and debugging output

---

### Enable / Disable a Job

```json
"enabled": true
```

- `true` → job is active and scheduled
- `false` → job is ignored (will not run)

---

### Schedule: cron (calendar-based)

Run every day at 02:30 (local timezone):

```json
"schedule": {
  "kind": "cron",
  "expr": "30 2 * * *",
  "tz": "Asia/Karachi"
}
```

Run every 5 minutes:

```json
"expr": "*/5 * * * *"
```

---

### Schedule: every (interval-based)

Run every 10 seconds:

```json
"schedule": {
  "kind": "every",
  "everyMs": 10000
}
```

Run every 1 hour:

```json
"everyMs": 3600000
```

---

### Schedule: at (one-time execution)

Run once at a specific date/time:

```json
"schedule": {
  "kind": "at",
  "at": "2026-02-20 10:00",
  "tz": "Asia/Karachi"
}
```

Rules:

- Format must be **YYYY-MM-DD HH:MM** (24-hour)
- Timezone is required
- Converted automatically to `atMs` internally

---

### deleteAfterRun

```json
"deleteAfterRun": true
```

- Applies only to `kind: "at"`
- `true` → job is removed after it runs
- `false` → job is disabled after it runs

---

### Payload: execute an external script

Run a Python script:

```json
"payload": {
  "kind": "exec",
  "message": "py C:\CronBot\scripts\backup.py"
}
```

Run a batch file:

```json
"message": "C:\CronBot\scripts\cleanup.bat"
```

Run an executable:

```json
"message": "C:\Tools\sync.exe --force"
```

---

### Payload: simple message (no execution)

```json
"payload": {
  "kind": "message",
  "message": "Send weekly report"
}
```

Handled however your `on_job(job)` function decides.

---

### State (Read-only – managed by Cronbot)

```json
"state": {
  "nextRunAtMs": null,
  "lastRunAtMs": null,
  "lastStatus": null,
  "lastError": null
}
```

- Automatically updated by cronbot
- Do **not** modify manually

---

### Timestamps (Optional Metadata)

```json
"createdAtMs": 0,
"updatedAtMs": 0
```

- Used for bookkeeping
- Safe to leave as `0`

---

## Summary

Cronbot provides:

- Explicit, human-readable scheduling
- Strict and predictable formats
- Full timezone support
- Script execution via payloads
- Clear separation between scheduling (WHEN) and execution (WHAT)

This design keeps cronbot simple, reliable, and safe to extend.
