
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from .models import *
from .serializers import *


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def warehouse_location_list_view(request):

    locations = (
        WarehouseLocation.objects
        .select_related("pallet")
        .all()
    )

    serializer = WarehouseLocationSerializer(
        locations,
        many=True,
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def warehouse_location_detail_view(request, pk):

    try:
        location = (
            WarehouseLocation.objects
            .select_related("pallet")
            .get(pk=pk)
        )

    except WarehouseLocation.DoesNotExist:
        return Response(
            {"error": "Warehouse location not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = WarehouseLocationSerializer(location)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def shuttle_status_view(request):

    shuttle = Shuttle.objects.first()

    if shuttle is None:
        return Response(
            {"error": "Shuttle information is not available."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = ShuttleSerializer(shuttle)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK,
    )
