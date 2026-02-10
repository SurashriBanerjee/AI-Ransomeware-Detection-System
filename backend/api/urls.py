from django.urls import path
from detection.views import log_activity, status_api
from alerts.views import get_alerts

urlpatterns = [
    path('log/', log_activity, name='log_activity'),
    path('alerts/', get_alerts, name='get_alerts'),
    path('status/', status_api, name='status_api'),   # ✅ NEW
]


