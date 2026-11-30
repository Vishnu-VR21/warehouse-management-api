
from rest_framework.test import APITestCase, APIClient
from rest_framework.authtoken.models import Token

from accounts.models import User
from warehouse.models import WarehouseLocation
from pallets.models import Pallet


class WarehouseAPITests(APITestCase):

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

        # Create all 25 warehouse locations.
        self.locations = []

        for row in range(1, 6):
            for column in ["A", "B", "C", "D", "E"]:
                location = WarehouseLocation.objects.create(
                    row_number=row,
                    column_letter=column,
                )
                self.locations.append(location)

        self.location_list_url = "/api/warehouse/"

        self.a1 = WarehouseLocation.objects.get(
            row_number=1,
            column_letter="A",
        )

        self.storage_location = WarehouseLocation.objects.get(
            row_number=1,
            column_letter="B",
        )

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

    def test_admin_can_view_warehouse_locations(self):
        self.authenticate(self.admin)

        response = self.client.get(self.location_list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 25)

    def test_auditor_can_view_warehouse_locations(self):
        self.authenticate(self.auditor)

        response = self.client.get(self.location_list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 25)

    def test_technician_can_view_warehouse_locations(self):
        self.authenticate(self.technician)

        response = self.client.get(self.location_list_url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 25)

    def test_unauthenticated_user_cannot_view_warehouse(self):
        response = self.client.get(self.location_list_url)

        self.assertEqual(response.status_code, 401)

    def test_a1_is_transfer_location(self):
        self.authenticate(self.admin)

        response = self.client.get(self.location_list_url)

        a1_data = next(
            item for item in response.data
            if item["code"] == "A1"
        )

        self.assertEqual(a1_data["location_type"], "transfer")

    def test_other_locations_are_storage_locations(self):
        self.authenticate(self.admin)

        response = self.client.get(self.location_list_url)

        storage_locations = [
            item for item in response.data
            if item["location_type"] == "storage"
        ]

        self.assertEqual(len(storage_locations), 24)

    def test_location_detail_returns_correct_location(self):
        self.authenticate(self.admin)

        response = self.client.get(
            f"/api/warehouse/{self.storage_location.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["code"], "B1")

    def test_nonexistent_location_returns_404(self):
        self.authenticate(self.admin)

        response = self.client.get("/api/warehouse/9999/")

        self.assertEqual(response.status_code, 404)

    def test_occupied_location_returns_pallet_details(self):
        Pallet.objects.create(
            pallet_number="TEST-PLT-001",
            barcode="TEST-BC-001",
            product_name="Test Product",
            quantity=10,
            location=self.storage_location,
        )

        self.authenticate(self.admin)

        response = self.client.get(self.location_list_url)

        occupied_location = next(
            item for item in response.data
            if item["code"] == "B1"
        )

        self.assertTrue(occupied_location["is_occupied"])
        self.assertEqual(
            occupied_location["pallet"]["pallet_number"],
            "TEST-PLT-001",
        )

    def test_empty_location_has_no_pallet(self):
        self.authenticate(self.admin)

        response = self.client.get(
            f"/api/warehouse/{self.storage_location.id}/"
        )

        self.assertFalse(response.data["is_occupied"])
        self.assertIsNone(response.data["pallet"])
