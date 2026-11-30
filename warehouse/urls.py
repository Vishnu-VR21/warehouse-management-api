
from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.warehouse_location_list_view,
        name="warehouse-location-list",
    ),

    path(
        "<int:pk>/",
        views.warehouse_location_detail_view,
        name="warehouse-location-detail",
    ),

    path(
        "shuttle/",
        views.shuttle_status_view,
        name="shuttle-status",
    ),
]
