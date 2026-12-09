import uuid

from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Team(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=45)
    manager = models.ForeignKey(User, on_delete=models.PROTECT, related_name="managed_teams")
    members = models.ManyToManyField(
        User,
        through="api_geoprofs.TeamMember",
        related_name="teams",
    )


class TeamMember(models.Model):
    pk = models.CompositePrimaryKey("team_id", "member_id")
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    member = models.ForeignKey(User, on_delete=models.CASCADE)