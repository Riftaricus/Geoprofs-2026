from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class Leave(models.Model):
    class LeaveType(models.TextChoices):
        SICK = "sick"
        HOLIDAY = "holiday"
        PERSONAL = "personal"
        SPECIAL = "special"
        STUDY = "study"

    class LeaveStatus(models.TextChoices):
        PENDING = "pending"
        ACCEPTED = "accepted"
        REJECTED = "rejected"

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    reason = models.CharField(max_length=100)
    type = models.CharField(
        max_length=20,
        choices=LeaveType.choices,
        default=LeaveType.HOLIDAY,
    )

    status = models.CharField(
        max_length=20,
        choices=LeaveStatus.choices,
        default=LeaveStatus.PENDING
    )

    comment = models.CharField(max_length=100, null=True, blank=True)