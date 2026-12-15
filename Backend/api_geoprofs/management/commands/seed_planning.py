import random

from datetime import datetime, time, timedelta, date
from api_geoprofs.models.leave import Leave
from api_geoprofs.models.leave_balance import LeaveBalance
from api_geoprofs.models.planning_item import PlanningItem
from api_geoprofs.models.team import Team
from api_geoprofs.models.user_data import UserData
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

User = get_user_model()


class Command(BaseCommand):
    help = "Creates test users with:\n" \
            " - personal data\n" \
            " - seed planning items\n" \
            " - leave requests \n" \
            " - leave balance"

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Testgebruikers controleren...")

        users = self.seed_users()
        today = timezone.localdate()

        #verwijder eerdere seeddata, zodat de seeder opnieuw
        #uitgevoerd kan worden zonder dubbele planningitems
        PlanningItem.objects.filter(
            title__startswith="[SEED]"
        ).delete()

        Leave.objects.filter(
            reason__startswith="[SEED]"
        ).delete()

        for user in users:
            self.stdout.write(
                f"Planning aanmaken voor {user}..."
            )

            self.seed_leave_balance(user)
            self.seed_user_data(user, today)
            self.seed_work_items(user, today)
            self.seed_leave_items(user, today)

        self.seed_team(users)

        self.stdout.write(self.style.SUCCESS(f"Seeder succesvol uitgevoerd voor {len(users)} gebruikers."))

    def seed_users(self):
        test_users = [
            {
                "username": "seed_user1",
                "email": "seed_user1@example.com",
                "password": "TestPassword123!",
            },
            {
                "username": "seed_user2",
                "email": "seed_user2@example.com",
                "password": "TestPassword123!",
            },
            {
                "username": "seed_user3",
                "email": "seed_user3@example.com",
                "password": "TestPassword123!",
            },
            {
                "username": "test",
                "email": "test@example.com",
                "password": "test1!",
            },
            #manager van het seed-team, zie seed_team()
            {
                "username": "seed_manager",
                "email": "seed_manager@example.com",
                "password": "TestPassword123!",
            },
        ]

        users = []

        for data in test_users:
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={"email": data["email"]},
            )

            user.email = data["email"]
            
            user.set_password(data["password"])
            user.is_active = True
            user.save()

            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Gebruiker aangemaakt: {user.username}"
                    )
                )
            else:
                self.stdout.write(
                    f"Testgebruiker bijgewerkt: {user.username}"
                )

            users.append(user)

        return users

    def seed_team(self, users):
        """
        Maak een team aan met seed_manager als manager en seed_user1 t/m 3
        als leden. Zo ziet de manager hun openstaande verlofaanvragen op
        de pagina 'Verlof beoordelen'.
        """
        by_username = {user.username: user for user in users}
        manager = by_username["seed_manager"]

        team, _ = Team.objects.get_or_create(
            name="[SEED] Team",
            defaults={"manager": manager},
        )

        team.manager = manager
        team.save()

        team.members.set(
            [by_username[f"seed_user{number}"] for number in (1, 2, 3)]
        )

        self.stdout.write(f"  Team '{team.name}' met {team.members.count()} leden aangemaakt.")

    def seed_leave_balance(self, user):
        """
        Geef elke testgebruiker een verlofsaldo in uren
        (200 totaal, 40 gebruikt = 160 uur resterend).
        """
        LeaveBalance.objects.update_or_create(
            user=user,
            defaults={"total_balance": 200, "used_balance": 40},
        )

    def make_datetime(self, date, hour, minute=0):
        """
        Maak een timezone-aware datetime voor een bepaalde datum en tijd.
        """
        value = datetime.combine(date, time(hour, minute))

        if timezone.is_naive(value):
            value = timezone.make_aware(value)

        return value

    def seed_work_items(self, user, today):
        """
        Maak werkmomenten en lunchpauzes aan voor de komende werkdagen.
        """
        created = 0

        for offset in range(7):
            date = today + timedelta(days=offset)

            #geen planning aanmaken voor zaterdag en zondag.
            if date.weekday() >= 5:
                continue

            #werkdag: 09:00 - 17:00.
            PlanningItem.objects.create(
                author=user,
                title="[SEED] Werkdag",
                item_type=PlanningItem.ItemType.WORK,
                time_start=self.make_datetime(date, 9),
                time_end=self.make_datetime(date, 17),
            )

            #ik heb break maar toegevoegd alleen ja... we werken met dagen 
            PlanningItem.objects.create(
                author=user,
                title="[SEED] Lunchpauze",
                item_type=PlanningItem.ItemType.BREAK,
                time_start=self.make_datetime(date, 12),
                time_end=self.make_datetime(date, 12, 30),
            )

            created += 2

        self.stdout.write(f"  {created} werk- en pauzemomenten aangemaakt.")

    def seed_leave_items(self, user, today):
        """
        Maak verlofaanvragen met pending, accepted en denied status.
        """
        examples = [
            {
                "offset": 7,
                "duration": 1,
                "status": Leave.LeaveStatus.PENDING,
                "reason": "[SEED] Privéafspraak",
                "title": "[SEED] Verlofaanvraag",
            },
            {
                "offset": 14,
                "duration": 2,
                "status": Leave.LeaveStatus.ACCEPTED,
                "reason": "[SEED] Vakantie",
                "title": "[SEED] Goedgekeurd verlof",
            },
            {
                "offset": 21,
                "duration": 1,
                "status": Leave.LeaveStatus.REJECTED,
                "reason": "[SEED] Persoonlijke reden",
                "title": "[SEED] Afgewezen verlof",
            },
        ]

        for example in examples:
            start_date = today + timedelta(
                days=example["offset"]
            )

            end_date = start_date + timedelta(
                days=example["duration"] - 1
            )

            leave = Leave.objects.create(
                user=user,
                start_date=start_date,
                end_date=end_date,
                reason=example["reason"],
                type=Leave.LeaveType.HOLIDAY,
                status=example["status"],
                comment="Aangemaakt door de planning-seeder.",
            )

            #maak een PlanningItem aan voor elke verlofdag.
            current_date = start_date

            while current_date <= end_date:
                PlanningItem.objects.create(
                    author=user,
                    title=example["title"],
                    item_type=PlanningItem.ItemType.LEAVE,
                    time_start=self.make_datetime(
                        current_date, 0
                    ),
                    time_end=self.make_datetime(
                        current_date + timedelta(days=1), 0
                    ),
                    leave=leave,
                )

                current_date += timedelta(days=1)

        self.stdout.write("  3 verlofaanvragen aangemaakt.")

    def seed_user_data(self, user, today):
        first_names = ["[SEED] John", "[SEED] Jane"]
        last_names = ["[SEED] Doe", "[SEED] Dont"]

        user_data, created = UserData.objects.update_or_create(
            user=user,
            defaults={
                "first_name": random.choice(first_names),
                "last_name": random.choice(last_names),
                "phone_number": random.randint(111111, 999999),
                "address": "examplestreet",
                "postcode": "6666LF",
                "birth_date": today,
                "country": "atlantis",
                "city": "hell",
                "bsn": 876534,
            },
        )