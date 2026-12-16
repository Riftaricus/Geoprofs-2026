from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework import permissions, status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
    throttle_classes,
)
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from api_geoprofs.serializers.reset_password_serializer import (
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
)

User = get_user_model()

@api_view(["POST"])
@authentication_classes([])
@permission_classes([permissions.AllowAny])
def password_reset_request(request):
    serializers = PasswordResetRequestSerializer(data=request.data)
    serializers.is_valid(raise_exception=True)
    email = serializers.validated_data['email']
    user = User.objects.filter(email__iexact=email, is_active=True).first()

    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        link = f"{settings.FRONTEND_RESET_URL}?uid={uid}&token={token}"

        send_mail(
            subject="Reset your password",
            message=f"Click the link to reset your password:\n\n{link}",
            from_email=None,
            recipient_list=[user.email]
        )
    return Response(
        {"detail": "If that email exists, a reset link has been sent."},
        status=status.HTTP_200_OK
    )

@api_view(["POST"])
@authentication_classes([])
@permission_classes([permissions.AllowAny])
def password_reset_confirm(request):
    serializer = PasswordResetConfirmSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(
        {"detail": "Password has been reset."},
        status=status.HTTP_200_OK,
    )

