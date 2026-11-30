
from django.core.management.base import BaseCommand
from warehouse.models import Shuttle


class Command(BaseCommand):

    help = "Initialize the default warehouse shuttle"

    def handle(self, *args, **options):

        shuttle, created = Shuttle.objects.get_or_create(
            shuttle_id="SHUTTLE-001",
            defaults={
                "status": Shuttle.Status.IDLE,
                "battery_level": 100,
            },
        )

        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    "Default shuttle created successfully."
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    "Default shuttle already exists. No changes made."
                )
            )

        self.stdout.write(
            f"Shuttle: {shuttle.shuttle_id}"
        )
        self.stdout.write(
            f"Status: {shuttle.status}"
        )
        self.stdout.write(
            f"Battery: {shuttle.battery_level}%"
        )
