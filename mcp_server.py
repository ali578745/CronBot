from pathlib import Path
from fastmcp import FastMCP

from cron.service import CronService
from cron.types import CronSchedule

from contextlib import asynccontextmanager

cron = CronService(
    store_path=Path("cron_store.json")
)

@asynccontextmanager
async def lifespan(app):
    await cron.start()
    yield
    cron.stop()

mcp = FastMCP(
    name="cron-service",
    lifespan=lifespan
)



@mcp.tool()
async def add_job(
    name: str,
    message: str,
    schedule_kind: str,
    every_seconds: int | None = None,
    at_ms: int | None = None,
):
    """
    Create a new scheduled reminder/job.

    Use this tool when the user wants to ADD a new reminder or scheduled task.

    Parameters:
    - name:
        Short title for the job.
        Example: "Submit report"

    - message:
        Reminder text shown when the job runs.
        Example: "Submit the quarterly report"

    - schedule_kind:
        One of:
        - "every" → repeating job
        - "at" → one-time job

    If schedule_kind == "every":
        - every_seconds (REQUIRED):
            Interval in seconds.
            Example: every 600 seconds (10 minutes)

    If schedule_kind == "at":
        - at_ms (REQUIRED):
            UNIX timestamp in milliseconds.

    IMPORTANT DATE RULE FOR THE LLM:
    - If the user provides a date/time, YOU MUST convert it to milliseconds.
    - If the date is unclear or missing, ask the user to provide it in
      this EXACT format:

        "DD Mon YYYY HH:MM"

      Example:
        "20 Feb 2026 09:00"

    Do NOT guess missing values.
    Ask follow-up questions if required fields are missing.
    """
    if schedule_kind == "every":
        if every_seconds is None:
            raise ValueError("every_seconds is required for 'every' schedule")

        schedule = CronSchedule(
            kind="every",
            every_ms=every_seconds * 1000
        )

    elif schedule_kind == "at":
        if at_ms is None:
            raise ValueError("at_ms is required for 'at' schedule")

        schedule = CronSchedule(
            kind="at",
            at_ms=at_ms
        )

    else:
        raise ValueError("Invalid schedule_kind")

    job = cron.add_job(
        name=name,
        schedule=schedule,
        message=message
    )

    return {
        "id": job.id,
        "name": job.name,
        "next_run_at_ms": job.state.next_run_at_ms
    }


@mcp.tool()
async def update_job(
    job_id: str,
    name: str | None = None,
    message: str | None = None,
    schedule_kind: str | None = None,
    every_seconds: int | None = None,
    at_ms: int | None = None,
):
    """
    Update an existing scheduled job.

    Use this tool when the user wants to MODIFY a reminder.

    The user may update:
    - name only
    - message only
    - schedule only
    - or all fields together

    Parameters:
    - job_id:
        ID of the job to update.

    Optional updates:
    - name:
        New job title.

    - message:
        New reminder text.

    Schedule updates:
    - schedule_kind:
        One of:
        - "every"
        - "at"

    If schedule_kind == "every":
        - every_seconds (REQUIRED)

    If schedule_kind == "at":
        - at_ms (REQUIRED)

    IMPORTANT BEHAVIOR:
    - If the schedule is updated, the job will be re-enabled automatically.
    - Do NOT call this tool if nothing is being updated.

    DATE FORMAT TO ASK USER FOR:
        "DD Mon YYYY HH:MM"

    Example:
        "05 Mar 2026 18:30"
    """
    schedule = None

    if schedule_kind:
        if schedule_kind == "every":
            if every_seconds is None:
                raise ValueError("every_seconds is required")

            schedule = CronSchedule(
                kind="every",
                every_ms=every_seconds * 1000
            )

        elif schedule_kind == "at":
            if at_ms is None:
                raise ValueError("at_ms is required")

            schedule = CronSchedule(
                kind="at",
                at_ms=at_ms
            )

        else:
            raise ValueError("Invalid schedule_kind")

    ok = cron.update_job(
        job_id,
        name=name,
        message=message,
        schedule=schedule
    )

    return {"updated": ok}


@mcp.tool()
async def list_jobs(include_disabled: bool = False):
    """
    List scheduled jobs.

    Use this tool when the user asks:
    - "What reminders do I have?"
    - "List my scheduled tasks"

    Parameters:
    - include_disabled:
        If True, include disabled or completed one-time jobs.

    Returns:
    - id
    - name
    - message
    - enabled
    - next_run_at_ms
    """
    jobs = cron.list_jobs(include_disabled=include_disabled)
    return [
        {
            "id": j.id,
            "name": j.name,
            "message": j.payload.message,
            "enabled": j.enabled,
            "next_run_at_ms": j.state.next_run_at_ms
        }
        for j in jobs
    ]


@mcp.tool()
async def delete_job(job_id: str):
    """
    Delete a scheduled job permanently.

    Use this tool when the user wants to REMOVE a reminder completely.

    Parameters:
    - job_id:
        ID of the job to delete.
    """
    return {"removed": cron.remove_job(job_id)}

if __name__ == "__main__":
    mcp.run(host="0.0.0.0", port=8000, transport="sse")