
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status

from accounts.permissions import IsAuditorOrAdmin

from warehouse.models import WarehouseLocation
from pallets.models import Pallet

from .models import *
from .serializers import *


@api_view(["GET"])
@permission_classes([IsAuditorOrAdmin])
def dashboard_summary_view(request):

    # Get all storage locations, excluding transfer point A1.
    storage_locations = WarehouseLocation.objects.exclude(
        row_number=1,
        column_letter="A",
    )

    total_locations = storage_locations.count()

    # Count pallets occupying storage locations.
    occupied_locations = Pallet.objects.filter(
        location__in=storage_locations
    ).count()

    free_locations = total_locations - occupied_locations

    occupancy_percentage = (
        round((occupied_locations / total_locations) * 100, 2)
        if total_locations > 0
        else 0
    )

    dashboard_data = {
        "total_locations": total_locations,
        "occupied_locations": occupied_locations,
        "free_locations": free_locations,
        "occupancy_percentage": occupancy_percentage,
    }

    serializer = DashboardSummarySerializer(data=dashboard_data)
    serializer.is_valid(raise_exception=True)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuditorOrAdmin])
def dashboard_history_view(request):

    snapshots = DailyWarehouseSnapshot.objects.order_by(
        "-snapshot_date"
    )[:7]

    # Reverse the records so the chart displays oldest to newest.
    snapshots = list(reversed(snapshots))

    serializer = DailyWarehouseSnapshotSerializer(
        snapshots,
        many=True,
    )

    return Response(
        {
            "total_days": len(snapshots),
            "history": serializer.data,
        },
        status=status.HTTP_200_OK,
    )
