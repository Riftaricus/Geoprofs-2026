from datetime import datetime, time, timedelta

from django.utils import timezone

from api_geoprofs.models.leave import Leave

LEAVES = (
    {
        "offset": 7,
        "duration": 1,
        "status": Leave.LeaveStatus.PENDING,
        "type": Leave.LeaveType.HOLIDAY,
        "reason": "[SEED] Privéafspraak",
        "title": "[SEED] Verlofaanvraag",
        "comment": "Aangemaakt door de planning-seeder.",
    },
    {
        "offset": 14,
        "duration": 2,
        "status": Leave.LeaveStatus.ACCEPTED,
        "type": Leave.LeaveType.HOLIDAY,
        "reason": "[SEED] Vakantie",
        "title": "[SEED] Goedgekeurd verlof",
        "comment": "Aangemaakt door de planning-seeder.",
    },
    {
        "offset": 21,
        "duration": 1,
        "status": Leave.LeaveStatus.REJECTED,
        "type": Leave.LeaveType.HOLIDAY,
        "reason": "[SEED] Persoonlijke reden",
        "title": "[SEED] Afgewezen verlof",
        "comment": "Aangemaakt door de planning-seeder.",
    },
)


def seed_leaves(users, today):
    Leave.objects.filter(reason__startswith="[SEED]").delete()
    created_count = 0

    for user in users:
        for leave in LEAVES:
            start_date = today + timedelta(days=leave["offset"])
            end_date = start_date + timedelta(days=leave["duration"] - 1)
            start_datetime = timezone.make_aware(
                datetime.combine(start_date, time.min)
            )
            end_datetime = timezone.make_aware(
                datetime.combine(end_date, time.min)
            )
            _, created = Leave.objects.get_or_create(
                user=user,
                start_date=start_datetime,
                end_date=end_datetime,
                reason=leave["reason"],
                type=leave["type"],
                status=leave["status"],
                comment=leave["comment"],
            )
            if created:
                created_count += 1

    return created_count
