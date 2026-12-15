from rest_framework import serializers

from api_geoprofs.models import UserData


class UserDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserData
        fields = [
            "id",
            "first_name",
            "middle_name",
            "last_name",
            "phone_number",
            "address",
            "postcode",
            "birth_date",
            "bsn",
            "city",
            "province",
            "country",
            "total_leave_balance",
        ]
