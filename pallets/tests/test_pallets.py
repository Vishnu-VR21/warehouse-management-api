
from rest_framework.test import APITestCase, APIClient
from rest_framework.authtoken.models import Token

from accounts.models import User
from warehouse.models import WarehouseLocation
from pallets.models import Pallet


class PalletAPITests(APITestCase):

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

        self.a1 = WarehouseLocation.objects.create(
            row_number=1,
            column_letter="A",
        )

        self.storage_location = WarehouseLocation.objects.create(
            row_number=1,
            column_letter="B",
        )

        self.second_storage_location = WarehouseLocation.objects.create(
            row_number=1,
            column_letter="C",
        )

        self.load_url = "/api/pallets/load/"
        self.unload_url = "/api/pallets/unload/"
        self.list_url = "/api/pallets/"

        self.valid_pallet_data = {
            "pallet_number": "PLT-001",
            "barcode": "BC-001",
            "product_name": "Test Product",
            "quantity": 10,
            "destination_location_id": self.storage_location.id,
        }

    def authenticate(self, user):
        token, _ = Token.objects.get_or_create(user=user)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

    def create_pallet(self, location=None):
        return Pallet.objects.create(
            pallet_number="PLT-EXISTING",
            barcode="BC-EXISTING",
            product_name="Existing Product",
            quantity=5,
            location=location or self.storage_location,
        )

    # -------------------------
    # PALLET LIST AND DETAILS
    # -------------------------

    def test_authenticated_user_can_view_pallet_list(self):
        self.authenticate(self.technician)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_user_cannot_view_pallet_list(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 401)

    def test_pallet_detail_returns_correct_pallet(self):
        pallet = self.create_pallet()

        self.authenticate(self.admin)

        response = self.client.get(
            f"/api/pallets/{pallet.id}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["pallet_number"],
            "PLT-EXISTING",
        )

    def test_nonexistent_pallet_returns_404(self):
        self.authenticate(self.admin)

        response = self.client.get("/api/pallets/9999/")

        self.assertEqual(response.status_code, 404)

    # -------------------------
    # PALLET LOADING
    # -------------------------

    def test_technician_can_load_pallet(self):
        self.authenticate(self.technician)

        response = self.client.post(
            self.load_url,
            self.valid_pallet_data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Pallet.objects.filter(
                pallet_number="PLT-001"
            ).exists()
        )

    def test_admin_can_load_pallet(self):
        self.authenticate(self.admin)

        response = self.client.post(
            self.load_url,
            self.valid_pallet_data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

    def test_auditor_cannot_load_pallet(self):
        self.authenticate(self.auditor)

        response = self.client.post(
            self.load_url,
            self.valid_pallet_data,
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_loading_duplicate_pallet_number_is_rejected(self):
        self.create_pallet()

        self.authenticate(self.technician)

        response = self.client.post(
            self.load_url,
            self.valid_pallet_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_duplicate_barcode_is_rejected(self):
        self.create_pallet()

        data = {
            **self.valid_pallet_data,
            "pallet_number": "PLT-NEW",
            "barcode": "BC-EXISTING",
        }

        self.authenticate(self.technician)

        response = self.client.post(
            self.load_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_into_occupied_location_is_rejected(self):
        self.create_pallet()

        data = {
            **self.valid_pallet_data,
            "pallet_number": "PLT-NEW",
            "barcode": "BC-NEW",
        }

        self.authenticate(self.technician)

        response = self.client.post(
            self.load_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_into_a1_is_rejected(self):
        data = {
            **self.valid_pallet_data,
            "destination_location_id": self.a1.id,
        }

        self.authenticate(self.technician)

        response = self.client.post(
            self.load_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_loading_with_zero_quantity_is_rejected(self):
        data = {
            **self.valid_pallet_data,
            "quantity": 0,
        }

        self.authenticate(self.technician)

        response = self.client.post(
            self.load_url,
            data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    # -------------------------
    # PALLET UNLOADING
    # -------------------------

    def test_technician_can_unload_pallet(self):
        pallet = self.create_pallet()

        self.authenticate(self.technician)

        response = self.client.post(
            self.unload_url,
            {"pallet_id": pallet.id},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["pallet"]["id"],
            pallet.id,
        )

        self.assertEqual(
            response.data["pallet"]["pallet_number"],
            "PLT-EXISTING",
        )
        self.assertFalse(
            Pallet.objects.filter(pk=pallet.id).exists()
        )

    def test_admin_can_unload_pallet(self):
        pallet = self.create_pallet()

        self.authenticate(self.admin)

        response = self.client.post(
            self.unload_url,
            {"pallet_id": pallet.id},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

    def test_auditor_cannot_unload_pallet(self):
        pallet = self.create_pallet()

        self.authenticate(self.auditor)

        response = self.client.post(
            self.unload_url,
            {"pallet_id": pallet.id},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(
            Pallet.objects.filter(pk=pallet.id).exists()
        )

    def test_unloading_nonexistent_pallet_is_rejected(self):
        self.authenticate(self.technician)

        response = self.client.post(
            self.unload_url,
            {"pallet_id": 9999},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_unloading_frees_storage_location(self):
        pallet = self.create_pallet()

        self.authenticate(self.technician)

        response = self.client.post(
            self.unload_url,
            {"pallet_id": pallet.id},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            Pallet.objects.filter(
                location=self.storage_location
            ).exists()
        )
