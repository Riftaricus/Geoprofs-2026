from datetime import datetime, time, timedelta

from django.utils import timezone

from api_geoprofs.management.commands.seeders.leaves import LEAVES
from api_geoprofs.models.leave import Leave
from api_geoprofs.models.planning_item import PlanningItem

WORK_DAYS_TO_SEED = 7

WORK_ITEMS = (
    {
        "title": "[SEED] Werkdag",
        "item_type": PlanningItem.ItemType.WORK,
        "start_hour": 9,
        "start_minute": 0,
        "end_hour": 17,
        "end_minute": 0,
    },
    {
        "title": "[SEED] Lunchpauze",
        "item_type": PlanningItem.ItemType.BREAK,
        "start_hour": 12,
        "start_minute": 0,
        "end_hour": 12,
        "end_minute": 30,
    },
)


def clear_seeded_planning_items():
    deleted_count, _ = PlanningItem.objects.filter(
        title__startswith="[SEED]"
    ).delete()
    return deleted_count


def make_datetime(date, hour, minute=0):
    value = datetime.combine(date, time(hour, minute))
    if timezone.is_naive(value):
        value = timezone.make_aware(value)
    return value


def seed_work_items(users, today):
    created_count = 0

    for user in users:
        for offset in range(WORK_DAYS_TO_SEED):
            date = today + timedelta(days=offset)
            if date.weekday() >= 5:
                continue

            for item_data in WORK_ITEMS:
                _, created = PlanningItem.objects.get_or_create(
                    author=user,
                    title=item_data["title"],
                    item_type=item_data["item_type"],
                    time_start=make_datetime(
                        date,
                        item_data["start_hour"],
                        item_data["start_minute"],
                    ),
                    time_end=make_datetime(
                        date,
                        item_data["end_hour"],
                        item_data["end_minute"],
                    ),
                )
                if created:
                    created_count += 1

    return created_count


def seed_leave_items(users):
    created_count = 0
    leaves_by_reason = {leave["reason"]: leave for leave in LEAVES}
    seeded_leaves = Leave.objects.filter(
        user__in=users,
        reason__in=leaves_by_reason,
    )

    for leave in seeded_leaves:
        leave_data = leaves_by_reason[leave.reason]
        current_date = timezone.localtime(leave.start_date).date()
        end_date = timezone.localtime(leave.end_date).date()

        while current_date <= end_date:
            _, created = PlanningItem.objects.get_or_create(
                author=leave.user,
                title=leave_data["title"],
                item_type=PlanningItem.ItemType.LEAVE,
                time_start=make_datetime(current_date, 0),
                time_end=make_datetime(current_date + timedelta(days=1), 0),
                leave=leave,
            )
            if created:
                created_count += 1
            current_date += timedelta(days=1)

    return created_count
