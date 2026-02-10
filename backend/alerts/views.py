from rest_framework.decorators import api_view
from rest_framework.response import Response
from alerts.models import Alert

@api_view(['GET'])
def get_alerts(request):
    alerts = Alert.objects.order_by('-timestamp')[:20]

    data = [
        {
            "level": alert.level,
            "message": alert.message,
            "timestamp": alert.timestamp
        }
        for alert in alerts
    ]

    return Response({"alerts": data})

