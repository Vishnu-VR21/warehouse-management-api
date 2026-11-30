
from django.urls import path
from . import views

urlpatterns = [
    path("", views.pallet_list_view, name="pallet-list"),

    path("<int:pk>/", views.pallet_detail_view, name="pallet-detail"),

    path("load/", views.pallet_load_view, name="pallet-load"),

    path("unload/", views.pallet_unload_view, name="pallet-unload"),
]
