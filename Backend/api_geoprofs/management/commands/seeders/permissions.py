from api_geoprofs.models import Permission

PERMISSIONS = (
    {
        "action": "roles.read",
        "description": "View roles.",
    },
    {
        "action": "roles.create",
        "description": "Create roles.",
    },
    {
        "action": "roles.update",
        "description": "Update roles.",
    },
    {
        "action": "roles.delete",
        "description": "Delete roles.",
    },
    {
        "action": "audit_logs.read",
        "description": "View audit logs.",
    },
)


def seed_permissions():
    created_count = 0

    for data in PERMISSIONS:
        _, created = Permission.objects.get_or_create(
            action=data["action"],
            defaults={"description": data["description"]},
        )
        if created:
            created_count += 1

    return created_count
