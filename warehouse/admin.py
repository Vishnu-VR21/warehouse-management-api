
from django.contrib import admin

from .models import *


@admin.register(WarehouseLocation)
class WarehouseLocationAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "row_number",
        "column_letter",
        "location_type",
    )

    ordering = ("row_number", "column_letter")

@admin.register(Shuttle)
class ShuttleAdmin(admin.ModelAdmin):

    list_display = (
        "shuttle_id",
        "status",
        "battery_level",
        "updated_at",
    )

    list_filter = ("status",)

    search_fields = ("shuttle_id",)