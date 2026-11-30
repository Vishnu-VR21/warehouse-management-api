
from django.db import models
from django.db.models import Q


class WarehouseLocation(models.Model):

    class Column(models.TextChoices):
        A = "A", "A"
        B = "B", "B"
        C = "C", "C"
        D = "D", "D"
        E = "E", "E"

    row_number = models.PositiveSmallIntegerField()

    column_letter = models.CharField(
        max_length=1,
        choices=Column.choices,
    )

    class Meta:
        ordering = ["row_number", "column_letter"]

        constraints = [
            models.UniqueConstraint(
                fields=["row_number", "column_letter"],
                name="unique_warehouse_location",
            ),
            models.CheckConstraint(
                condition=Q(row_number__gte=1) & Q(row_number__lte=5),
                name="valid_warehouse_row",
            ),
        ]

    @property
    def code(self):
        return f"{self.column_letter}{self.row_number}"

    @property
    def location_type(self):
        if self.code == "A1":
            return "transfer"

        return "storage"

    def __str__(self):
        return self.code

class Shuttle(models.Model):

    class Status(models.TextChoices):
        IDLE = "idle", "Idle"
        MOVING = "moving", "Moving"
        LOADING = "loading", "Loading"
        UNLOADING = "unloading", "Unloading"
        MAINTENANCE = "maintenance", "Maintenance"
        ERROR = "error", "Error"

    shuttle_id = models.CharField(
        max_length=50,
        unique=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IDLE,
    )

    battery_level = models.PositiveSmallIntegerField(
        default=100,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(battery_level__gte=0) & Q(battery_level__lte=100),
                name="valid_shuttle_battery_level",
            ),
        ]

    def __str__(self):
        return f"{self.shuttle_id} - {self.status}"
