
from rest_framework import serializers

from .models import Pallet
from warehouse.models import WarehouseLocation


class PalletSerializer(serializers.ModelSerializer):

    location_code = serializers.CharField(
        source="location.code",
        read_only=True,
    )

    class Meta:
        model = Pallet

        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "location",
            "location_code",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class PalletLoadSerializer(serializers.Serializer):

    pallet_number = serializers.CharField(
        max_length=50,
    )

    barcode = serializers.CharField(
        max_length=100,
    )

    product_name = serializers.CharField(
        max_length=255,
    )

    quantity = serializers.IntegerField(
        min_value=1,
    )

    destination_location_id = serializers.IntegerField(
        min_value=1,
    )

    def validate_destination_location_id(self, value):

        if not WarehouseLocation.objects.filter(pk=value).exists():
            raise serializers.ValidationError(
                "The selected warehouse location does not exist."
            )

        location = WarehouseLocation.objects.get(pk=value)

        if location.code == "A1":
            raise serializers.ValidationError(
                "A1 is a transfer point and cannot be used for storage."
            )

        return value

    def validate_pallet_number(self, value):

        if Pallet.objects.filter(pallet_number=value).exists():
            raise serializers.ValidationError(
                "A pallet with this pallet number already exists."
            )

        return value

    def validate_barcode(self, value):

        if Pallet.objects.filter(barcode=value).exists():
            raise serializers.ValidationError(
                "A pallet with this barcode already exists."
            )

        return value


class PalletUnloadSerializer(serializers.Serializer):

    pallet_id = serializers.IntegerField(
        min_value=1,
    )

    def validate_pallet_id(self, value):

        if not Pallet.objects.filter(pk=value).exists():
            raise serializers.ValidationError(
                "The selected pallet does not exist."
            )

        return value
