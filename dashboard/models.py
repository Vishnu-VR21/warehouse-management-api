
from django.db import models
from django.db.models import Q


class DailyWarehouseSnapshot(models.Model):

    snapshot_date = models.DateField(
        unique=True,
    )

    occupied_locations = models.PositiveSmallIntegerField()

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["snapshot_date"]

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(occupied_locations__gte=0)
                    & Q(occupied_locations__lte=24)
                ),
                name="valid_daily_warehouse_occupancy",
            ),
        ]

    @property
    def free_locations(self):
        return 24 - self.occupied_locations

    def __str__(self):
        return (
            f"{self.snapshot_date} - "
            f"{self.occupied_locations} occupied"
        )
