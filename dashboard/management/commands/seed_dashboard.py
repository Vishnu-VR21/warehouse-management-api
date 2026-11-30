
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from dashboard.models import DailyWarehouseSnapshot
from pallets.models import Pallet


class Command(BaseCommand):

    help = "Generate seven days of warehouse occupancy history"

    @transaction.atomic
    def handle(self, *args, **options):

        today = timezone.localdate()

        current_occupancy = Pallet.objects.filter(
            location__row_number__gte=1,
            location__row_number__lte=5,
        ).exclude(
            location__row_number=1,
            location__column_letter="A",
        ).count()

        # Sample occupancy for the previous six days.
        sample_history = [5, 7, 6, 9, 8, 10]

        created_count = 0
        updated_count = 0

        for days_ago, occupied in enumerate(
            reversed(sample_history),
            start=1,
        ):

            snapshot_date = today - timedelta(days=days_ago)

            snapshot, created = (
                DailyWarehouseSnapshot.objects.update_or_create(
                    snapshot_date=snapshot_date,
                    defaults={
                        "occupied_locations": occupied,
                    },
                )
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        # Today's snapshot always reflects actual warehouse occupancy.
        snapshot, created = (
            DailyWarehouseSnapshot.objects.update_or_create(
                snapshot_date=today,
                defaults={
                    "occupied_locations": current_occupancy,
                },
            )
        )

        if created:
            created_count += 1
        else:
            updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Dashboard history initialized successfully."
            )
        )

        self.stdout.write(
            f"Created snapshots: {created_count}"
        )

        self.stdout.write(
            f"Updated snapshots: {updated_count}"
        )

        self.stdout.write(
            f"Today's occupancy: {current_occupancy}/24"
        )
