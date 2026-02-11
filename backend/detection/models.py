from django.db import models

class FileActivity(models.Model):

    EVENT_CHOICES = [
        ("MODIFY", "Modify"),
        ("RENAME", "Rename"),
        ("DELETE", "Delete"),
        ("CREATE", "Create"),
        ("ENCRYPT", "Encrypt"),
    ]

    filename = models.CharField(max_length=255)
    event = models.CharField(max_length=10, choices=EVENT_CHOICES)
    process = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.filename} | {self.event} | {self.process}"

