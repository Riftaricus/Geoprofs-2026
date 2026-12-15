from api_geoprofs.models.leave_balance import LeaveBalance

LEAVE_BALANCES = (
    {
        "total_balance": 200,
        "used_balance": 40,
    },
)


def seed_leave_balances(users):
    balance_data = LEAVE_BALANCES[0]
    created_count = 0

    for user in users:
        _, created = LeaveBalance.objects.get_or_create(
            user=user,
            defaults=balance_data,
        )
        if created:
            created_count += 1

    return created_count
