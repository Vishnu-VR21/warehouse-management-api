
from rest_framework import serializers

from .models import *


class DashboardSummarySerializer(serializers.Serializer):

    total_locations = serializers.IntegerField()

    occupied_locations = serializers.IntegerField()

    free_locations = serializers.IntegerField()

    occupancy_percentage = serializers.FloatField()


class DailyWarehouseSnapshotSerializer(serializers.ModelSerializer):

    free_locations = serializers.IntegerField(read_only=True)

    occupancy_percentage = serializers.SerializerMethodField()

    class Meta:
        model = DailyWarehouseSnapshot

        fields = [
            "snapshot_date",
            "occupied_locations",
            "free_locations",
            "occupancy_percentage",
        ]

    def get_occupancy_percentage(self, obj):

        return round(
            (obj.occupied_locations / 24) * 100,
            2,
        )
