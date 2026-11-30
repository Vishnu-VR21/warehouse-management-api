# Warehouse Management API

## Overview

REST API for a Warehouse Management System built with Django and Django REST Framework.

The API supports authentication, role-based access control, warehouse location management, pallet loading and unloading, shuttle information, and dashboard statistics.

## Tech Stack

- Python
- Django
- Django REST Framework
- SQLite (default database)
- Django REST Framework Token Authentication

## Base URL

Local development:

`http://127.0.0.1:8000/api/`

## Authentication

The API uses token-based authentication.

For protected endpoints, include the token in the request header:

```http
Authorization: Token YOUR_AUTH_TOKEN
```

### Authentication endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/auth/login/` | Authenticate a user and obtain a token | Public |
| POST | `/auth/logout/` | Invalidate the current token | Authenticated |
| GET | `/auth/me/` | Get the current user's information | Authenticated |

### Login request

```json
{
  "username": "demo_technician",
  "password": "YOUR_PASSWORD"
}
```

A successful login returns an authentication token and user information.

## User management

These endpoints are restricted to Admin users.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/auth/users/` | List users |
| POST | `/auth/users/` | Create a user |
| GET | `/auth/users/{id}/` | Retrieve user details |
| PUT | `/auth/users/{id}/` | Update a user |
| PATCH | `/auth/users/{id}/` | Partially update a user |
| DELETE | `/auth/users/{id}/` | Deactivate a user |
| POST | `/auth/users/{id}/reset-password/` | Reset a user's password |

## Warehouse

All authenticated users can access warehouse information.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/warehouse/` | Retrieve all 25 warehouse locations |
| GET | `/warehouse/{id}/` | Retrieve a specific location |
| GET | `/warehouse/shuttle/` | Retrieve shuttle information |

The warehouse contains 25 locations arranged in a 5 × 5 grid.

- A1 is the transfer point.
- The remaining 24 locations are storage locations.
- Each storage location can contain one pallet.

## Pallets

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/pallets/` | List pallets | Authenticated |
| GET | `/pallets/{id}/` | Retrieve pallet details | Authenticated |
| POST | `/pallets/load/` | Load a pallet into a storage location | Admin, Technician |
| POST | `/pallets/unload/` | Unload a pallet | Admin, Technician |

### Load pallet request

```json
{
  "pallet_number": "PLT-001",
  "barcode": "BAR-001",
  "product_name": "Sample Product",
  "quantity": 10,
  "destination_location": 2
}
```

The destination must be a valid, unoccupied storage location. A1 cannot be selected as a storage destination.

### Unload pallet request

```json
{
  "pallet_id": 1
}
```

A successful unload removes the pallet from the inventory and makes its former storage location available.

## Dashboard

Dashboard endpoints are available to Admin and Auditor users.

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/dashboard/` | Retrieve current warehouse occupancy statistics | Admin, Auditor |
| GET | `/dashboard/history/` | Retrieve the latest seven daily occupancy snapshots | Admin, Auditor |

The dashboard summary includes:

- Total storage locations
- Occupied locations
- Free locations
- Occupancy percentage

The history endpoint provides daily occupancy snapshots for reporting.

## User roles and permissions

| Feature | Admin | Auditor | Technician |
|---|---|---|---|
| View warehouse locations | Yes | Yes | Yes |
| View pallet information | Yes | Yes | Yes |
| View shuttle information | Yes | Yes | Yes |
| Load pallets | Yes | No | Yes |
| Unload pallets | Yes | No | Yes |
| View dashboard | Yes | Yes | No |
| View occupancy history | Yes | Yes | No |
| Manage users | Yes | No | No |

Permissions are enforced by the backend API, not just by frontend navigation.

## Common HTTP status codes

| Status | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 400 | Invalid request or validation error |
| 401 | Authentication required or invalid |
| 403 | User does not have permission |
| 404 | Requested resource not found |

## Demo environment

The project includes a management command to initialize demo users and warehouse data:

```bash
python manage.py seed_demo
```

The command uses environment variables to configure demo account usernames and passwords. See the project setup instructions for the required variables.

## Testing

Run the backend test suite:

```bash
python manage.py test accounts.tests warehouse.tests pallets.tests dashboard.tests -v 2
```

The test suite covers authentication, role permissions, warehouse locations, pallet operations, and dashboard statistics.