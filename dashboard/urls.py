
from django.urls import path

from . import views


urlpatterns = [
    path(
        "",
        views.dashboard_summary_view,
        name="dashboard-summary",
    ),

    path(
        "history/",
        views.dashboard_history_view,
        name="dashboard-history",
    ),
]
