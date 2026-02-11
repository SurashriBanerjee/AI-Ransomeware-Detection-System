from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Alert


@api_view(["GET"])
def alerts_api(request):
    """
    Returns latest alerts.
    Optional query params:
      - limit (default 50)
    """
    limit = int(request.GET.get("limit", 50))
    qs = Alert.objects.all().order_by("-timestamp")[:limit]

    data = [
        {
            "id": a.id,
            "level": a.level,
            "message": a.message,
            "timestamp": a.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for a in qs
    ]

    return Response({"count": Alert.objects.count(), "alerts": data}, status=status.HTTP_200_OK)


@api_view(["DELETE"])
def clear_alerts_api(request):
    """
    Deletes all alerts (demo-friendly).
    """
    deleted, _ = Alert.objects.all().delete()
    return Response({"status": "cleared", "deleted": deleted}, status=status.HTTP_200_OK)
