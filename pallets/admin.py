
from django.contrib import admin

from .models import Pallet


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):

    list_display = (
        "pallet_number",
        "barcode",
        "product_name",
        "quantity",
        "location",
        "created_at",
    )

    search_fields = (
        "pallet_number",
        "barcode",
        "product_name",
    )

    list_filter = ("location",)
