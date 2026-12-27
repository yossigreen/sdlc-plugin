"""Track the time box of a timed assignment.

Usage:
  python3 clock.py start <work-folder> <minutes> [--started-at HH:MM]
  python3 clock.py status <work-folder>
  python3 clock.py exclude <work-folder> <minutes>   (a break that doesn't count)
"""

import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path

# Time kept free of feature work at the end, for review, README and the practice defense.
RESERVED_SHARE = 0.30
MAXIMUM_RESERVED_MINUTES = 35


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    start = commands.add_parser("start")
    start.add_argument("work_folder", type=Path)
    start.add_argument("minutes", type=int)
    start.add_argument("--started-at", help="HH:MM today, if the time box began earlier")

    status = commands.add_parser("status")
    status.add_argument("work_folder", type=Path)

    exclude = commands.add_parser("exclude")
    exclude.add_argument("work_folder", type=Path)
    exclude.add_argument("minutes", type=int)
    return parser.parse_args()


def resolve_start_time(started_at: str | None, now: datetime) -> datetime:
    if started_at is None:
        return now
    clock_time = datetime.strptime(started_at, "%H:%M").time()
    start_time = datetime.combine(now.date(), clock_time)
    if start_time > now:
        raise SystemExit(f"--started-at {started_at} is in the future")
    return start_time


def start_clock(clock_file: Path, minutes: int, started_at: str | None, now: datetime) -> None:
    if minutes <= 0:
        raise SystemExit("minutes must be positive")
    if clock_file.exists():
        raise SystemExit(f"The clock is already running: {clock_file}. Use 'status'.")
    start_time = resolve_start_time(started_at, now)
    clock_file.parent.mkdir(parents=True, exist_ok=True)
    clock_file.write_text(json.dumps({"start": start_time.isoformat(), "minutes": minutes}))


def read_clock(clock_file: Path) -> dict:
    if not clock_file.exists():
        raise SystemExit("No clock is running: this assignment has no time box.")
    return json.loads(clock_file.read_text())


def exclude_break(clock_file: Path, minutes: int, now: datetime) -> None:
    clock = read_clock(clock_file)
    new_start_time = datetime.fromisoformat(clock["start"]) + timedelta(minutes=minutes)
    if minutes <= 0 or new_start_time > now:
        raise SystemExit("minutes must be positive and no longer than the time already used")
    clock["start"] = new_start_time.isoformat()
    clock_file.write_text(json.dumps(clock))


def print_status(clock_file: Path, now: datetime) -> None:
    clock = read_clock(clock_file)
    total_minutes = clock["minutes"]
    start_time = datetime.fromisoformat(clock["start"])
    end_time = start_time + timedelta(minutes=total_minutes)
    reserved_minutes = min(MAXIMUM_RESERVED_MINUTES, round(total_minutes * RESERVED_SHARE))
    freeze_time = end_time - timedelta(minutes=reserved_minutes)

    minutes_left = int((end_time - now).total_seconds() // 60)
    minutes_to_freeze = int((freeze_time - now).total_seconds() // 60)

    print(f"Now {now:%H:%M} | started {start_time:%H:%M} | ends {end_time:%H:%M}")
    if "last_check" in clock:
        minutes_since_check = int((now - datetime.fromisoformat(clock["last_check"])).total_seconds() // 60)
        print(f"{minutes_since_check} min since the last check")
    clock_file.write_text(json.dumps({**clock, "last_check": now.isoformat()}))

    if minutes_left < 0:
        print(f"OVER TIME by {-minutes_left} min")
    elif minutes_to_freeze <= 0:
        print(f"{minutes_left} min left | FEATURE FREEZE since {freeze_time:%H:%M}: review, README and defense only")
    else:
        print(f"{minutes_left} min left | {minutes_to_freeze} min of feature work until the freeze at {freeze_time:%H:%M}")


def main() -> None:
    arguments = parse_arguments()
    clock_file = arguments.work_folder / "clock.json"
    now = datetime.now()
    if arguments.command == "start":
        start_clock(clock_file, arguments.minutes, arguments.started_at, now)
    elif arguments.command == "exclude":
        exclude_break(clock_file, arguments.minutes, now)
    print_status(clock_file, now)


if __name__ == "__main__":
    main()
