from django.contrib.auth import get_user_model
from rest_framework import serializers

from api_geoprofs.models import Team

User = get_user_model()


class TeamMembersSerializer(serializers.Serializer):
    members = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=User.objects.all(),
    )

    def validate_members(self, members):
        member_ids = [member.pk for member in members]
        if len(member_ids) != len(set(member_ids)):
            raise serializers.ValidationError("Members must not contain duplicates.")
        return members

class TeamSerializer(serializers.ModelSerializer):
    manager_id = serializers.PrimaryKeyRelatedField(
        source="manager",
        queryset=User.objects.all(),
    )

    class Meta:
        model = Team
        fields = ["id", "name", "manager_id"]
        read_only_fields = ["id"]
