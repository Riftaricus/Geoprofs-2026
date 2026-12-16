from rest_framework import serializers

from api_geoprofs.models import Notification


class NotificationSerializer(serializers.HyperlinkedModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "user_id", "title", "description", "timestamp"]