from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import FileActivity
from .serializers import FileActivitySerializer
from .risk_engine import calculate_risk


@api_view(['POST'])
def log_activity(request):
    serializer = FileActivitySerializer(data=request.data)

    if serializer.is_valid():
        activity = serializer.save()

        ev = (serializer.validated_data.get("event") or "").upper()
        risk = calculate_risk(ev)

        return Response(
            {
                "status": "logged",
                "file": activity.filename,
                "event": activity.event,
                "risk": risk,
            },
            status=status.HTTP_201_CREATED
        )

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def status_api(request):
    """
    Dashboard API:
    Returns:
    {
      "risk": int,
      "modified": int,
      "renamed": int,
      "proc": int
    }
    """

    # ✅ base queryset (NOT sliced)
    qs = FileActivity.objects.all()

    # ✅ counts must be done on unsliced queryset
    modified = qs.filter(event__iexact="MODIFY").count()
    renamed = qs.filter(event__iexact="RENAME").count()
    proc = qs.exclude(process__isnull=True).exclude(process="").values("process").distinct().count()

    # ✅ risk calculated from only recent 50 (slicing allowed here because we don't filter afterward)
    recent = qs.order_by("-timestamp")[:50]
    risk = 0
    for a in recent:
        ev = (a.event or "").upper()
        risk = max(risk, calculate_risk(ev))

    return Response(
        {
            "risk": int(risk),
            "modified": int(modified),
            "renamed": int(renamed),
            "proc": int(proc),
        },
        status=status.HTTP_200_OK
    )
