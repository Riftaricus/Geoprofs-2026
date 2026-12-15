from django.db import transaction

from api_geoprofs.models import Role


ROLES = (
    {
        "name": "Werknemer",
        "description": "Een werknemer is een A.",
    },
    {
        "name": "Manager",
        "description": "Een manager is een B.",
    },
    {
        "name": "Office Manager",
        "description": "Een office manager is een C.",
    },
    {
        "name": "Administrator",
        "description": "Een administrator is een D.",
    }
)


def seed_roles():
    created_count = 0

    for data in ROLES:
        _, created = Role.objects.get_or_create(
            role_name=data["name"],
            defaults={"description": data["description"]},
        )
        
        if created:
            created_count += 1

    return created_count
