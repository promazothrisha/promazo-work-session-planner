
from datetime import timedelta


def find_free_slots(work_start, work_end, busy_blocks):

    free_slots = []

    busy_blocks = sorted(
        busy_blocks,
        key=lambda block: block[0]
    )

    current_time = work_start

    for start, end in busy_blocks:

        if end <= start:
            continue

        if end <= work_start or start >= work_end:
            continue

        start = max(start, work_start)
        end = min(end, work_end)

        if start > current_time:
            free_slots.append((current_time, start))

        current_time = max(current_time, end)

    if current_time < work_end:
        free_slots.append((current_time, work_end))

    return free_slots


def schedule_tasks(tasks, free_slots):

    scheduled = []
    unscheduled = []

    free_slots = sorted(
        free_slots,
        key=lambda slot: slot[0]
    )

    for task in tasks:

        duration = timedelta(
            minutes=task["duration"]
        )

        if duration <= timedelta(0):
            raise ValueError(
                "Task duration must be positive."
            )

        found_slot = False

        for i, (start, end) in enumerate(free_slots):

            if end - start >= duration:

                task_end = start + duration

                scheduled.append({
                    "task": task["name"],
                    "start": start,
                    "end": task_end
                })

                free_slots[i] = (task_end, end)

                found_slot = True
                break

        if not found_slot:
            unscheduled.append(task)

    scheduled.sort(
        key=lambda task: task["start"]
    )

    return scheduled, unscheduled
