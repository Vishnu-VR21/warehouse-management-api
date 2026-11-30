
from django.contrib import admin

from .models import *


@admin.register(DailyWarehouseSnapshot)
class DailyWarehouseSnapshotAdmin(admin.ModelAdmin):

    list_display = (
        "snapshot_date",
        "occupied_locations",
        "free_locations",
        "created_at",
    )

    ordering = ("-snapshot_date",)

    readonly_fields = ("created_at",)
