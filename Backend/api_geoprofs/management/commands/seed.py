from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from api_geoprofs.management.commands.seeders import (
    clear_seeded_planning_items,
    get_seed_users,
    seed_leave_balances,
    seed_leaves,
    seed_leave_items,
    seed_permissions,
    seed_roles,
    seed_work_items,
    seed_users,
    seed_team
)


class Command(BaseCommand):
    help = "Seed the database with custom data."

    @transaction.atomic
    def handle(self, *args, **options):
        users_created = seed_users()
        users = get_seed_users()
        today = timezone.localdate()

        clear_seeded_planning_items()
        leave_balances_created = seed_leave_balances(users)
        leaves_created = seed_leaves(users, today)
        work_items_created = seed_work_items(users, today)
        leave_items_created = seed_leave_items(users)
        permissions_created = seed_permissions()
        roles_created = seed_roles()
        teams_created = seed_team(users)

        self.stdout.write(
            self.style.SUCCESS(
                "Seeding successfully executed: "
                f"{users_created} Users, "
                f"{leave_balances_created} Leave Balances, "
                f"{leaves_created} Leaves, "
                f"{work_items_created + leave_items_created} Planning Items, "
                f"{permissions_created} Permissions, "
                f"{roles_created} Roles created, "
                f"{teams_created} Teams created."
            )
        )
