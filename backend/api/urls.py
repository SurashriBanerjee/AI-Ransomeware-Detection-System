# backend/api/urls.py

from django.urls import path

from detection.views import (
    log_activity,
    status_api,
    logs_api,
)

from alerts.views import (
    alerts_api,
    clear_alerts_api,
)

from core.views import system_status_api


urlpatterns = [

    # -------------------------
    # Detection APIs
    # -------------------------
    path("log/", log_activity, name="log_activity"),
    path("status/", status_api, name="status_api"),
    path("logs/", logs_api, name="logs_api"),

    # -------------------------
    # Alerts APIs
    # -------------------------
    path("alerts/", alerts_api, name="alerts_api"),
    path("alerts/clear/", clear_alerts_api, name="clear_alerts_api"),

    # -------------------------
    # System Status API
    # -------------------------
    path("system-status/", system_status_api, name="system_status_api"),
]
