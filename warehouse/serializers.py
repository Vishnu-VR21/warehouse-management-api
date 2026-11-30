
from rest_framework import serializers

from .models import *


class WarehouseLocationSerializer(serializers.ModelSerializer):

    code = serializers.CharField(read_only=True)

    location_type = serializers.CharField(read_only=True)

    is_occupied = serializers.SerializerMethodField()

    pallet = serializers.SerializerMethodField()

    class Meta:
        model = WarehouseLocation

        fields = [
            "id",
            "code",
            "row_number",
            "column_letter",
            "location_type",
            "is_occupied",
            "pallet",
        ]

    def get_is_occupied(self, obj):
        return getattr(obj, "pallet", None) is not None

    def get_pallet(self, obj):

        pallet = getattr(obj, "pallet", None)

        if pallet is None:
            return None

        return {
            "id": pallet.id,
            "pallet_number": pallet.pallet_number,
            "barcode": pallet.barcode,
            "product_name": pallet.product_name,
            "quantity": pallet.quantity,
        }

class ShuttleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle

        fields = [
            "id",
            "shuttle_id",
            "status",
            "battery_level",
            "updated_at",
        ]

        read_only_fields = fields