
from django.db import models
from django.db.models import Q

from warehouse.models import WarehouseLocation


class Pallet(models.Model):

    pallet_number = models.CharField(
        max_length=50,
        unique=True,
    )

    barcode = models.CharField(
        max_length=100,
        unique=True,
    )

    product_name = models.CharField(
        max_length=255,
    )

    quantity = models.PositiveIntegerField()

    location = models.OneToOneField(
        WarehouseLocation,
        on_delete=models.PROTECT,
        related_name="pallet",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name="pallet_quantity_greater_than_zero",
            ),
        ]

    def __str__(self):
        return f"{self.pallet_number} - {self.product_name}"
