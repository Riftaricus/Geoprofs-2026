from api_geoprofs.models import Team



def seed_team(users):
    """
    Maak een team aan met seed_manager als manager en seed_user1 t/m 3
    als leden. Zo ziet de manager hun openstaande verlofaanvragen op
    de pagina 'Verlof beoordelen'.
    """
    by_username = {user.username: user for user in users}
    manager = by_username["test"]

    team, _ = Team.objects.get_or_create(
            name="[SEED] Team",
            defaults={"manager": manager},
    )

    team.manager = manager
    team.save()

    team.members.set(
            [by_username[f"seed_user{number}"] for number in (1, 2, 3)]
    )

    return 1