from django.contrib.auth import get_user_model
from django.db import models

from api_geoprofs.models.leave import Leave

User = get_user_model()
Team = "api_geoprofs.Team"


class PlanningItem(models.Model):
    class ItemType(models.TextChoices):
        WORK = "work", "Work"
        BREAK = "break", "Break"
        LEAVE = "leave", "Leave"

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="authored_planning_items",
    )
    title = models.CharField(max_length=100)
    time_start = models.DateTimeField()
    time_end = models.DateTimeField()
    item_type = models.CharField(max_length=45, choices=ItemType.choices)
    leave = models.ForeignKey(
        Leave,
        null=True,
        on_delete=models.SET_NULL,
    )
    users = models.ManyToManyField(
        User,
        through="api_geoprofs.PlanningItemUser",
        related_name="planning_items",
    )
    teams = models.ManyToManyField(
        Team,
        through="api_geoprofs.PlanningItemTeam",
        related_name="planning_items",
    )


class PlanningItemUser(models.Model):
    pk = models.CompositePrimaryKey("planning_item_id", "user_id")
    planning_item = models.ForeignKey(PlanningItem, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)


class PlanningItemTeam(models.Model):
    pk = models.CompositePrimaryKey("planning_item_id", "team_id")
    planning_item = models.ForeignKey(PlanningItem, on_delete=models.CASCADE)
    team = models.ForeignKey("api_geoprofs.Team", on_delete=models.CASCADE)
