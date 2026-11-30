
from django.core.management.base import BaseCommand
from django.db import transaction

from warehouse.models import WarehouseLocation


class Command(BaseCommand):

    help = "Create the default 5x5 warehouse locations"

    @transaction.atomic
    def handle(self, *args, **options):

        columns = ["A", "B", "C", "D", "E"]

        created_count = 0

        for row in range(1, 6):
            for column in columns:

                location, created = WarehouseLocation.objects.get_or_create(
                    row_number=row,
                    column_letter=column,
                )

                if created:
                    created_count += 1

        total_count = WarehouseLocation.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Warehouse initialization completed. "
                f"{created_count} locations created. "
                f"{total_count} total locations available."
            )
        )
