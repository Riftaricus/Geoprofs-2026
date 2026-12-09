from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

class UserData(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="user_data")
    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=45, unique=True)
    address = models.CharField(max_length=45, default="")
    postcode = models.CharField(max_length=45, default="")
    birth_date = models.DateField()
    country = models.CharField(max_length=45, blank=True, null=True)
    city = models.CharField(max_length=45)
    province = models.CharField(max_length=45, null=True)
    bsn = models.CharField(max_length=45)
    total_leave_balance = models.IntegerField(default=0)