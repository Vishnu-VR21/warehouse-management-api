
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from .models import Pallet
from warehouse.models import WarehouseLocation


@transaction.atomic
def load_pallet(
    *,
    pallet_number,
    barcode,
    product_name,
    quantity,
    destination_location_id,
):
    # Lock the destination where supported by the database.
    location = (
        WarehouseLocation.objects
        .select_for_update()
        .filter(pk=destination_location_id)
        .first()
    )

    if location is None:
        raise ValidationError({
            "destination_location": "Location does not exist."
        })

    if location.code == "A1":
        raise ValidationError({
            "destination_location": (
                "A1 is a transfer point, not a storage location."
            )
        })

    if Pallet.objects.filter(location=location).exists():
        raise ValidationError({
            "destination_location": "This location is already occupied."
        })

    if quantity <= 0:
        raise ValidationError({
            "quantity": "Quantity must be greater than zero."
        })

    # Use a nested transaction so an integrity failure rolls back
    # its savepoint without breaking the outer transaction.
    try:
        with transaction.atomic():
            pallet = Pallet.objects.create(
                pallet_number=pallet_number,
                barcode=barcode,
                product_name=product_name,
                quantity=quantity,
                location=location,
            )

    except IntegrityError:
        raise ValidationError({
            "error": (
                "Pallet could not be loaded. The pallet number, "
                "barcode, or destination location may already be in use."
            )
        })

    return pallet


@transaction.atomic
def unload_pallet(*, pallet_id):

    # Lock the pallet where supported by the database.
    pallet = (
        Pallet.objects
        .select_for_update()
        .filter(pk=pallet_id)
        .first()
    )

    if pallet is None:
        raise ValidationError({
            "pallet": "Pallet not found."
        })

    # Find the warehouse transfer point A1.
    transfer_location = (
        WarehouseLocation.objects
        .select_for_update()
        .filter(row_number=1, column_letter="A")
        .first()
    )

    if transfer_location is None:
        raise ValidationError({
            "location": "Warehouse transfer point A1 does not exist."
        })

    # A1 must not contain another pallet.
    if Pallet.objects.filter(location=transfer_location).exclude(
        pk=pallet.pk
    ).exists():
        raise ValidationError({
            "location": "Transfer point A1 is currently occupied."
        })

    # Preserve the response details before deleting the object.
    unloaded_pallet = {
        "id": pallet.pk,
        "pallet_number": pallet.pallet_number,
    }

    deleted_count, _ = pallet.delete()

    if deleted_count == 0:
        raise ValidationError({
            "pallet": "Pallet could not be unloaded because it no longer exists."
        })

    return unloaded_pallet
