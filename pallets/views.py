
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError

from accounts.permissions import IsTechnicianOrAdmin
from .models import Pallet
from .serializers import (
    PalletSerializer,
    PalletLoadSerializer,
    PalletUnloadSerializer,
)
from .services import load_pallet, unload_pallet


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def pallet_list_view(request):

    pallets = Pallet.objects.select_related("location").all()

    serializer = PalletSerializer(pallets, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def pallet_detail_view(request, pk):

    try:
        pallet = Pallet.objects.select_related("location").get(pk=pk)

    except Pallet.DoesNotExist:
        return Response(
            {"error": "Pallet not found."},
            status=status.HTTP_404_NOT_FOUND,
        )

    serializer = PalletSerializer(pallet)

    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([IsTechnicianOrAdmin])
def pallet_load_view(request):

    serializer = PalletLoadSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        pallet = load_pallet(**serializer.validated_data)

    except ValidationError as error:
        return Response(
            error.message_dict if hasattr(error, "message_dict")
            else {"error": error.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )

    response_serializer = PalletSerializer(pallet)

    return Response(
        {
            "message": "Pallet loaded successfully.",
            "pallet": response_serializer.data,
        },
        status=status.HTTP_201_CREATED,
    )



@api_view(["POST"])
@permission_classes([IsTechnicianOrAdmin])
def pallet_unload_view(request):

    serializer = PalletUnloadSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        unloaded_pallet = unload_pallet(
            pallet_id=serializer.validated_data["pallet_id"]
        )

    except ValidationError as error:
        return Response(
            error.message_dict if hasattr(error, "message_dict")
            else {"error": error.messages},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {
            "message": "Pallet unloaded successfully.",
            "pallet": unloaded_pallet,
        },
        status=status.HTTP_200_OK,
    )
