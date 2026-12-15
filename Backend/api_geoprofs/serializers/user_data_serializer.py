from rest_framework import serializers

from api_geoprofs.models import UserData


class UserDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserData
        fields = ["first_name", "last_name", "phone_number", "adress", "created_at", "updated_at"]
