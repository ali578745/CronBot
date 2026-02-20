import asyncio
import json
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from cronbot.cron.service import CronService

# Strict user input format for schedule.at
AT_FORMAT = "%Y-%m-%d %H:%M"  # example: "2026-02-20 10:00"


def normalize_jobs_json(store_path: Path) -> None:
    """
    Allow users to define one-time jobs with:
      schedule.kind = "at"
      schedule.at   = "YYYY-MM-DD HH:MM"   (STRICT)
      schedule.tz   = "Asia/Karachi"       (IANA timezone)

    This function converts schedule.at -> schedule.atMs (milliseconds)
    and writes the normalized result back to jobs.json.
    """
    if not store_path.exists():
        return

    data = json.loads(store_path.read_text(encoding="utf-8"))
    jobs = data.get("jobs", [])
    changed = False

    for job in jobs:
        sched = job.get("schedule", {})
        if sched.get("kind") != "at":
            continue

        # If already normalized, skip
        at_ms = sched.get("atMs")
        if isinstance(at_ms, int) and at_ms > 0:
            continue

        at_str = sched.get("at")
        tz = sched.get("tz")

        # Enforce strict format + tz
        if not isinstance(at_str, str) or not at_str.strip():
            raise ValueError(
                f'Job id="{job.get("id")}" has schedule.kind="at" but missing schedule.at '
                f'(required format: "{AT_FORMAT}", example: "2026-02-20 10:00").'
            )
        if not isinstance(tz, str) or not tz.strip():
            raise ValueError(
                f'Job id="{job.get("id")}" has schedule.kind="at" but missing schedule.tz '
                f'(example: "Asia/Karachi").'
            )

        # Convert local time in that tz -> epoch ms
        dt_naive = datetime.strptime(at_str.strip(), AT_FORMAT)
        dt = dt_naive.replace(tzinfo=ZoneInfo(tz.strip()))
        sched["atMs"] = int(dt.timestamp() * 1000)

        # Keep the human field schedule.at for readability
        # (cronbot ignores unknown fields anyway)
        changed = True

    if changed:
        store_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


# This function is called whenever a job is due
async def on_job(job):
    print(f"[REMINDER] {job.name}: {job.payload.message}")
    return "ok"

async def main():
    store_path = Path("jobs.json")

    # Option 1 preprocessing: convert schedule.at -> schedule.atMs
    normalize_jobs_json(store_path)

    svc = CronService(store_path=store_path, on_job=on_job)
    await svc.start()

    print(f"Cron service started. Store: {store_path.resolve()}")

    while True:
        await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
