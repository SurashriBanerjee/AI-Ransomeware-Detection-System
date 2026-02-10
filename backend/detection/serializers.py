from rest_framework import serializers
from .models import FileActivity

class FileActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = FileActivity
        fields = [
            "id",
            "filename",
            "event",
            "process",
            "timestamp",
        ]
