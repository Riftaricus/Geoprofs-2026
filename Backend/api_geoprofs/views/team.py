from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework import status as drf_status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from api_geoprofs.models import Team
from api_geoprofs.serializers import TeamMembersSerializer, TeamSerializer


@api_view(["GET", "POST", "PUT", "DELETE"])
@permission_classes([permissions.IsAuthenticated])
def teams(request):
    if request.method == "GET":
        team_list = Team.objects.select_related("manager").order_by("name")
        return Response(TeamSerializer(team_list, many=True).data)

    if request.method == "POST":
        serializer = TeamSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=drf_status.HTTP_201_CREATED)

    team_id = request.data.get("team_id")
    if not team_id:
        return Response(
            {"team_id": ["This field is required."]},
            status=drf_status.HTTP_400_BAD_REQUEST,
        )
    team = get_object_or_404(Team, pk=team_id)

    if request.method == "PUT":
        if not any(field in request.data for field in ("name", "manager_id")):
            return Response(
                {"detail": "Provide at least one of name or manager_id."},
                status=drf_status.HTTP_400_BAD_REQUEST,
            )
        serializer = TeamSerializer(team, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    team.delete()
    return Response(status=drf_status.HTTP_204_NO_CONTENT)


@api_view(["GET", "POST", "PUT", "DELETE"])
@permission_classes([permissions.IsAuthenticated])
def team_members(request, team_id):
    team = get_object_or_404(Team, pk=team_id)

    if request.method == "GET":
        members = team.members.order_by("pk").values_list("pk", flat=True)
        return Response({"team_id": team.pk, "members": list(members)})

    if request.method == "POST":
        serializer = TeamMembersSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        team.members.add(*serializer.validated_data["members"])
        members = team.members.order_by("pk").values_list("pk", flat=True)
        return Response({"team_id": team.pk, "members": list(members)})

    if request.method == "PUT":
        serializer = TeamMembersSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        team.members.set(serializer.validated_data["members"])
        members = team.members.order_by("pk").values_list("pk", flat=True)
        return Response({"team_id": team.pk, "members": list(members)})

    team.delete()
    return Response(status=drf_status.HTTP_204_NO_CONTENT)