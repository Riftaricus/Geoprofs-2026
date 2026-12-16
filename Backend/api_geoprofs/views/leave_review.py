from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework import status as drf_status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from api_geoprofs import functions
from api_geoprofs.models import Leave, LeaveBalance, PlanningItem
from api_geoprofs.services.leave_days import count_workdays


def _employee_name(user) -> str:
    data = getattr(user, "user_data", None)

    if data:
        return " ".join(
            part for part in (data.first_name, data.middle_name, data.last_name) if part
        )

    return getattr(user, "email", None) or str(user)


def _serialize(leave: Leave) -> dict:
    return {
        "id": leave.id,
        "employee_name": _employee_name(leave.user),
        "leave_type": leave.type,
        "start_date": leave.start_date,
        "end_date": leave.end_date,
        "workdays": count_workdays(leave.start_date, leave.end_date),
        "comment": leave.comment,
        "status": leave.status,
    }


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def leave_review_list(request):
    """Openstaande verlofaanvragen van de teams waarvan de gebruiker manager is."""
    leaves = (
        Leave.objects.filter(
            user__teams__manager=request.user,
            status=Leave.LeaveStatus.PENDING,
        )
        .select_related("user", "user__user_data")
        .distinct()
        .order_by("start_date")
    )

    return Response([_serialize(leave) for leave in leaves])


@api_view(["PATCH"])
@permission_classes([permissions.IsAuthenticated])
@transaction.atomic
def leave_review_detail(request, leave_id):
    """Keur een openstaande aanvraag goed (accepted) of af (rejected)."""
    leave = get_object_or_404(Leave.objects.select_related("user"), pk=leave_id)

    if not leave.user.teams.filter(manager=request.user).exists():
        return Response(
            {"detail": "Je bent niet de manager van deze werknemer."},
            status=drf_status.HTTP_403_FORBIDDEN,
        )

    new_status = request.data.get("status")

    if new_status not in (Leave.LeaveStatus.ACCEPTED, Leave.LeaveStatus.REJECTED):
        return Response(
            {"status": ["Kies 'accepted' of 'rejected'."]},
            status=drf_status.HTTP_400_BAD_REQUEST,
        )

    if leave.status != Leave.LeaveStatus.PENDING:
        return Response(
            {"detail": "Deze aanvraag is al beoordeeld."},
            status=drf_status.HTTP_409_CONFLICT,
        )

    leave.status = new_status
    leave.save(update_fields=["status"])

    period = f"{leave.start_date:%d-%m-%Y} t/m {leave.end_date:%d-%m-%Y}"

    if new_status == Leave.LeaveStatus.ACCEPTED:
        #de dagen gaan van 'gereserveerd' naar 'opgenomen'
        balance = LeaveBalance.objects.filter(user=leave.user).order_by("-id").first()

        if balance:
            balance.used_balance += count_workdays(leave.start_date, leave.end_date)
            balance.save(update_fields=["used_balance"])

        title, text = "Verlof goedgekeurd", f"Je aanvraag van {period} is goedgekeurd."
    else:
        #afgewezen verlof hoort niet meer in de planning
        PlanningItem.objects.filter(leave=leave).delete()

        title, text = "Verlof afgewezen", f"Je aanvraag van {period} is afgewezen."

    functions.log(f"Manager {request.user.id} beoordeelde verlof #{leave.id}: {new_status}", request.user.id)
    functions.notify(title, text, leave.user_id)

    return Response(_serialize(leave))
