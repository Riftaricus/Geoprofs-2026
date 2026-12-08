from rest_framework import serializers

from api_geoprofs.models import Team, TeamMember


class TeamMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeamMember
        fields = ["team_id", "member_id"]


class TeamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Team
        fields = ["id", "name", "manager_id"]
        read_only_fields = ["id"]
