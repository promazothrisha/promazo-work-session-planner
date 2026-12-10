
import re

from datetime import datetime, time, timedelta

from calendar_service import TIMEZONE

from scheduler import (
    find_free_slots,
    schedule_tasks
)


def parse_event_time(value):

    raw = value.get(
        "dateTime",
        value.get("date")
    )

    dt = datetime.fromisoformat(
        raw.replace("Z", "+00:00")
    )

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TIMEZONE)

    return dt.astimezone(TIMEZONE)


def is_work_session(event):

    if event.get("status") == "cancelled":
        return False

    if "dateTime" not in event.get("start", {}):
        return False

    title = event.get("summary", "")

    return bool(
        re.search(
            r"\b(sessions?|shifts?)\b",
            title,
            re.IGNORECASE
        )
    )


def detect_work_sessions(events):

    sessions = [
        event for event in events
        if is_work_session(event)
    ]

    return sorted(
        sessions,
        key=lambda event: parse_event_time(
            event["start"]
        )
    )


def merge_intervals(intervals):

    merged = []

    for start, end in sorted(intervals):

        if start >= end:
            continue

        if merged and start <= merged[-1][1]:

            previous_start, previous_end = merged[-1]

            merged[-1] = (
                previous_start,
                max(previous_end, end)
            )

        else:
            merged.append((start, end))

    return merged


def get_available_slots(
    events,
    selected_sessions,
    range_start,
    range_end
):

    session_ids = {
        session["id"]
        for session in selected_sessions
    }

    busy_blocks = []

    for event in events:

        if event.get("status") == "cancelled":
            continue

        if event.get("id") in session_ids:
            continue

        if event.get("transparency") == "transparent":
            continue

        if not event.get("start") or not event.get("end"):
            continue

        busy_blocks.append((
            parse_event_time(event["start"]),
            parse_event_time(event["end"])
        ))

    session_windows = []

    for session in selected_sessions:

        start = max(
            parse_event_time(session["start"]),
            range_start
        )

        end = min(
            parse_event_time(session["end"]),
            range_end
        )

        if start < end:
            session_windows.append((start, end))

    session_windows = merge_intervals(
        session_windows
    )

    all_free_slots = []

    for start, end in session_windows:

        free_slots = find_free_slots(
            start,
            end,
            busy_blocks
        )

        all_free_slots.extend(free_slots)

    return sorted(
        all_free_slots,
        key=lambda slot: slot[0]
    )


def generate_schedule(tasks, free_slots):

    return schedule_tasks(
        tasks,
        free_slots
    )


def total_minutes(intervals):

    return sum(
        (end - start).total_seconds() / 60
        for start, end in intervals
    )
