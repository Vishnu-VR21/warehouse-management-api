
import os

from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command

from accounts.models import User


class Command(BaseCommand):

    help = "Initialize warehouse demo accounts and application data"

    def handle(self, *args, **options):

        accounts = [
            {
                "username": os.getenv("EVAL_ADMIN_USERNAME"),
                "password": os.getenv("EVAL_ADMIN_PASSWORD"),
                "role": User.Role.ADMIN,
            },
            {
                "username": os.getenv("EVAL_AUDITOR_USERNAME"),
                "password": os.getenv("EVAL_AUDITOR_PASSWORD"),
                "role": User.Role.AUDITOR,
            },
            {
                "username": os.getenv("EVAL_TECHNICIAN_USERNAME"),
                "password": os.getenv("EVAL_TECHNICIAN_PASSWORD"),
                "role": User.Role.TECHNICIAN,
            },
        ]

        # Validate credentials before creating accounts.
        for account in accounts:

            if not account["username"] or not account["password"]:
                raise CommandError(
                    "All evaluation usernames and passwords "
                    "must be provided through environment variables."
                )

            password = account["password"]

            if not 12 <= len(password) <= 128:
                raise CommandError(
                    "Evaluation passwords must contain "
                    "12 to 128 characters."
                )

            if any(character.isspace() for character in password):
                raise CommandError(
                    "Evaluation passwords must not contain whitespace."
                )

        passwords = [account["password"] for account in accounts]

        if len(set(passwords)) != len(passwords):
            raise CommandError(
                "Each evaluation account must have a unique password."
            )

        # Create or update evaluation accounts.
        for account in accounts:

            user, created = User.objects.update_or_create(
                username=account["username"],
                defaults={
                    "role": account["role"],
                    "is_active": True,
                    "is_staff": False,
                    "is_superuser": False,
                },
            )

            user.set_password(account["password"])
            user.save()

            action = "created" if created else "updated"

            self.stdout.write(
                self.style.SUCCESS(
                    f"{account['role'].title()} account {action}."
                )
            )

        # Initialize application data.
        call_command("seed_warehouse")
        call_command("seed_shuttle")
        call_command("seed_dashboard")

        self.stdout.write(
            self.style.SUCCESS(
                "Demo environment initialized successfully."
            )
        )
