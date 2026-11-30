
from datetime import timedelta

from django.utils import timezone

from rest_framework.test import APITestCase, APIClient
from rest_framework.authtoken.models import Token

from accounts.models import User
from warehouse.models import WarehouseLocation
from pallets.models import Pallet
from dashboard.models import DailyWarehouseSnapshot


class DashboardAPITests(APITestCase):

    def setUp(self):
        self.client = APIClient()

        self.admin = User.objects.create_user(
            username="test_admin",
            password="TestPassword2026!",
            role=User.Role.ADMIN,
        )

        self.auditor = User.objects.create_user(
            username="test_auditor",
            password="TestPassword2026!",
            role=User.Role.AUDITOR,
        )

        self.technician = User.objects.create_user(
            username="test_technician",
            password="TestPassword2026!",
            role=User.Role.TECHNICIAN,
        )

        self.summary_url = "/api/dashboard/"
        self.history_url = "/api/dashboard/history/"

        # Create all 25 warehouse locations.
        for row in range(1, 6):
            for column in ["A", "B", "C", "D", "E"]:
                WarehouseLocation.objects.create(
                    row_number=row,
                    column_letter=column,
                )

        self.storage_locations = WarehouseLocation.objects.exclude(
            row_number=1,
            column_letter="A",
        )

        # Create three occupied storage locations.
        for index, location in enumerate(
            self.storage_locations[:3],
            start=1,
        ):
            Pallet.objects.create(
                pallet_number=f"PLT-{index}",
                barcode=f"BC-{index}",
                product_name=f"Product {index}",
                quantity=10,
                location=location,
            )

        # Create seven days of historical snapshots.
        today = timezone.localdate()

        for index in range(7):
            DailyWarehouseSnapshot.objects.create(
                snapshot_date=today - timedelta(days=6 - index),
                occupied_locations=index + 1,
            )

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

    # -------------------------
    # DASHBOARD SUMMARY
    # -------------------------

    def test_admin_can_view_dashboard_summary(self):
        self.authenticate(self.admin)

        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, 200)

    def test_auditor_can_view_dashboard_summary(self):
        self.authenticate(self.auditor)

        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, 200)

    def test_technician_cannot_view_dashboard_summary(self):
        self.authenticate(self.technician)

        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_view_summary(self):
        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, 401)

    def test_dashboard_summary_calculates_occupancy(self):
        self.authenticate(self.admin)

        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_locations"], 24)
        self.assertEqual(response.data["occupied_locations"], 3)
        self.assertEqual(response.data["free_locations"], 21)
        self.assertEqual(response.data["occupancy_percentage"], 12.5)

    # -------------------------
    # DASHBOARD HISTORY
    # -------------------------

    def test_admin_can_view_dashboard_history(self):
        self.authenticate(self.admin)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)

    def test_auditor_can_view_dashboard_history(self):
        self.authenticate(self.auditor)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)

    def test_technician_cannot_view_dashboard_history(self):
        self.authenticate(self.technician)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_view_history(self):
        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 401)

    def test_dashboard_history_returns_seven_records(self):
        self.authenticate(self.admin)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_days"], 7)
        self.assertEqual(len(response.data["history"]), 7)

    def test_dashboard_history_is_chronological(self):
        self.authenticate(self.admin)

        response = self.client.get(self.history_url)

        dates = [
            item["snapshot_date"]
            for item in response.data["history"]
        ]

        self.assertEqual(dates, sorted(dates))

    def test_dashboard_history_returns_occupancy_data(self):
        self.authenticate(self.admin)

        response = self.client.get(self.history_url)

        first_record = response.data["history"][0]

        self.assertEqual(first_record["occupied_locations"], 1)
        self.assertEqual(first_record["free_locations"], 23)
        self.assertEqual(first_record["occupancy_percentage"], 4.17)

    def test_dashboard_history_returns_latest_seven_records(self):
        today = timezone.localdate()

        DailyWarehouseSnapshot.objects.create(
            snapshot_date=today + timedelta(days=1),
            occupied_locations=8,
        )

        self.authenticate(self.admin)

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_days"], 7)

        dates = [
            item["snapshot_date"]
            for item in response.data["history"]
        ]

        self.assertEqual(dates[-1], (today + timedelta(days=1)).isoformat())
