from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from django.utils import timezone
from datetime import timedelta
import os
import joblib

from .models import FileActivity
from .serializers import FileActivitySerializer
from alerts.models import Alert

from .anomaly import extract_features

# -----------------------------
# Load ML model once
# -----------------------------
MODEL_PATH = os.path.join(os.path.dirname(__file__), "iforest_model.pkl")
model = None
if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
    except Exception:
        model = None

# -----------------------------
# Risk smoothing (EMA)
# -----------------------------
EMA_ALPHA = 0.25  # 0.15-0.35 good range. Higher = faster response
_ema_risk = None  # module-level memory (resets when server restarts)


def smooth_risk(raw_risk: float) -> int:
    global _ema_risk
    if _ema_risk is None:
        _ema_risk = raw_risk
    else:
        _ema_risk = (EMA_ALPHA * raw_risk) + ((1 - EMA_ALPHA) * _ema_risk)
    return int(round(_ema_risk))


def compute_level(risk: int, encrypt_count: int, spike_detected: bool) -> str:
    # 🚨 Auto CRITICAL escalation rules
    if risk >= 80 or encrypt_count >= 10 or spike_detected:
        return "CRITICAL"
    if risk >= 40:
        return "SUSPICIOUS"
    return "SAFE"


# ---------------------------------------------------------
# 1) LOG ACTIVITY API
# POST /api/log/
# ---------------------------------------------------------
@api_view(["POST"])
def log_activity(request):
    serializer = FileActivitySerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    activity = serializer.save()

    # If model exists, evaluate this event immediately and create alerts
    level = None
    is_anomaly = False

    if model:
        try:
            X = extract_features(activity)
            pred = model.predict(X)  # -1 anomaly, 1 normal
            is_anomaly = (pred[0] == -1)
        except Exception:
            is_anomaly = False

    # Create alert rules (you can tune these)
    # 1) encryption always suspicious/critical
    if (activity.event or "").upper() == "ENCRYPT":
        level = "CRITICAL"
    # 2) anomaly -> suspicious
    elif is_anomaly:
        level = "SUSPICIOUS"

    if level:
        Alert.objects.create(
            level=level,
            message=f"Suspicious behaviour detected: {activity.event} on {activity.filename}"
        )

    return Response(
        {
            "status": "logged",
            "file": activity.filename,
            "event": activity.event,
            "anomaly": is_anomaly,
            "alert_level": level or "SAFE"
        },
        status=status.HTTP_201_CREATED
    )


# ---------------------------------------------------------
# 2) STATUS API
# GET /api/status/
# ---------------------------------------------------------
@api_view(["GET"])
def status_api(request):
    """
    Advanced ML-based system risk summary for dashboard:
    - Uses recent 200 logs for stability
    - EMA smoothing for smoother meter
    - Time-based spike detection (last 2 minutes)
    - Auto escalation logic
    """

    # recent window for general risk
    recent_logs = list(FileActivity.objects.order_by("-timestamp")[:200])
    total = len(recent_logs)

    # spike window (last 2 minutes)
    now = timezone.now()
    spike_since = now - timedelta(minutes=2)
    spike_logs = list(FileActivity.objects.filter(timestamp__gte=spike_since).order_by("-timestamp"))

    # counts for UI
    modified = FileActivity.objects.filter(event__iexact="MODIFY").count()
    renamed = FileActivity.objects.filter(event__iexact="RENAME").count()
    encrypted_total = FileActivity.objects.filter(event__iexact="ENCRYPT").count()

    anomaly_count = 0
    encrypt_recent = 0
    spike_anomalies = 0

    if model and total > 0:
        # compute anomaly ratio in recent window
        for a in recent_logs:
            if (a.event or "").upper() == "ENCRYPT":
                encrypt_recent += 1
            try:
                X = extract_features(a)
                if model.predict(X)[0] == -1:
                    anomaly_count += 1
            except Exception:
                pass

        # raw risk from anomaly ratio
        raw_risk = (anomaly_count / total) * 100.0

        # extra boost for encryption in recent window
        raw_risk += (encrypt_recent * 3.0)

        # cap
        raw_risk = min(100.0, raw_risk)

        # spike anomaly count in last 2 minutes
        for a in spike_logs:
            try:
                X = extract_features(a)
                if model.predict(X)[0] == -1:
                    spike_anomalies += 1
            except Exception:
                pass

        spike_detected = spike_anomalies >= 5

        # 🔥 smoother meter
        risk = smooth_risk(raw_risk)

    else:
        # Fallback (no model)
        # Keep it simple but non-zero
        spike_detected = False
        raw_risk = min(100.0, (renamed * 2.0) + (encrypted_total * 10.0))
        risk = smooth_risk(raw_risk)

    level = compute_level(risk=risk, encrypt_count=encrypt_recent, spike_detected=spike_detected)

    return Response(
        {
            "risk": risk,
            "level": level,

            "total_recent": total,
            "anomalies_recent": anomaly_count,
            "encrypt_recent": encrypt_recent,

            "spike_detected": spike_detected,
            "spike_anomalies": spike_anomalies,

            # These are used by your chart formula in dashboard.js
            "modified": modified,
            "renamed": renamed,
            "proc": encrypted_total,
        },
        status=status.HTTP_200_OK
    )


# ---------------------------------------------------------
# 3) LOGS API
# GET /api/logs/?limit=50
# ---------------------------------------------------------
@api_view(["GET"])
def logs_api(request):
    limit = int(request.GET.get("limit", 50))
    logs_qs = FileActivity.objects.order_by("-timestamp")[:limit]
    serializer = FileActivitySerializer(logs_qs, many=True)

    return Response(
        {
            "count": FileActivity.objects.count(),
            "logs": serializer.data,
        },
        status=status.HTTP_200_OK
    )
