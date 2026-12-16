from django.contrib.auth import get_user_model

User = get_user_model()

USERS = (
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
)


def seed_users():
    created_count = 0

    for data in USERS:
        user, created = User.objects.get_or_create(
            username=data["username"],
            defaults={"email": data["email"]},
        )
        user.email = data["email"]
        user.set_password(data["password"])
        user.is_active = True
        user.save()
        if created:
            created_count += 1

    return created_count


def get_seed_users():
    usernames = [data["username"] for data in USERS]
    return User.objects.filter(username__in=usernames)
