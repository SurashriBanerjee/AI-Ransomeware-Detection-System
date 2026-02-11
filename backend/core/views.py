# backend/core/views.py

from datetime import timedelta

from django.shortcuts import render
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from detection.models import FileActivity

try:
    from alerts.models import Alert
except Exception:
    Alert = None


# ----------------------------
# Page render views (templates)
# ----------------------------

def home_page(request):
    return render(request, "frontend/index.html")   # or whatever your home file is called

def dashboard_page(request):
    return render(request, "frontend/pages/dashboard.html")

def alerts_page(request):
    return render(request, "frontend/pages/alerts.html")

def logs_page(request):
    return render(request, "frontend/pages/logs.html")

def system_status_page(request):
    return render(request, "frontend/pages/system_status.html")



# ----------------------------
# API: System Status
# ----------------------------

@api_view(["GET"])
def system_status_api(request):
    """
    Lightweight health/status summary for the System Status page.
    - db ok?
    - detection agent "running" heuristic = has logged activity recently
    - alerts table accessible?
    """
    now = timezone.now()

    # consider detection "running" if we saw a log within last N seconds
    agent_window_seconds = 30
    since = now - timedelta(seconds=agent_window_seconds)

    # ---- DB check (via detection table query) ----
    db_ok = True
    db_error = None
    try:
        # Forces a DB hit without loading a lot of data
        FileActivity.objects.order_by("-timestamp").values("id")[:1]
    except Exception as e:
        db_ok = False
        db_error = str(e)

    # ---- Detection agent status ----
    detection_ok = False
    last_activity_ts = None
    try:
        last = FileActivity.objects.order_by("-timestamp").first()
        if last:
            last_activity_ts = last.timestamp
            detection_ok = last.timestamp >= since
        else:
            detection_ok = False
    except Exception:
        detection_ok = False

    # ---- Alerts system status (optional) ----
    alerts_ok = None
    if Alert is not None:
        try:
            Alert.objects.count()
            alerts_ok = True
        except Exception:
            alerts_ok = False

    overall = "OK" if (db_ok and detection_ok) else "DEGRADED"

    return Response(
        {
            "overall": overall,
            "db": {"ok": db_ok, "error": db_error},
            "agents": {
                "detection": {
                    "ok": detection_ok,
                    "last_activity": last_activity_ts.isoformat() if last_activity_ts else None,
                    "window_seconds": agent_window_seconds,
                },
                "alerts": {"ok": alerts_ok},
            },
            "server_time": now.isoformat(),
        }
    )
