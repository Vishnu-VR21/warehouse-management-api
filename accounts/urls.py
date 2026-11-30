
from django.urls import path

from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("me/", views.current_user_view, name="current-user"),

    path(
        "users/",
        views.admin_user_list_create_view,
        name="admin-user-list-create",
    ),

    path(
        "users/<int:pk>/",
        views.admin_user_detail_view,
        name="admin-user-detail",
    ),

    path(
        "users/<int:pk>/reset-password/",
        views.admin_password_reset_view,
        name="admin-password-reset",
    ),
]
