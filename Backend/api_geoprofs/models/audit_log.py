from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    comment = models.CharField(max_length=255)
    timestamp = models.DateTimeField()