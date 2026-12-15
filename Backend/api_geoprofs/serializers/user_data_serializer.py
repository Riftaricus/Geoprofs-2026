from rest_framework import serializers

from api_geoprofs.models import UserRole

from api_geoprofs.models import UserData


class UserDataSerializer(serializers.ModelSerializer):
    role_name = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    def get_role_name(self, obj):
        assignment = UserRole.objects.filter(user=obj.user).select_related("role").first()
        if assignment:
            return assignment.role.role_name.lower()
        # Compatibiliteit met bestaande databases voordat rollen zijn ingezaaid.
        return "manager" if obj.user.managed_teams.exists() else "worker"

    def get_permissions(self, obj):
        assignment = UserRole.objects.filter(user=obj.user).prefetch_related("role__permissions").first()
        if not assignment:
            return []
        return list(assignment.role.permissions.order_by("action").values_list("action", flat=True))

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
            "role_name",
            "permissions",
        ]
