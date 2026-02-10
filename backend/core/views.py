from django.shortcuts import render

def home(request):
    return render(request, "frontend/index.html")

def dashboard(request):
    return render(request, "frontend/pages/dashboard.html")

def alerts_page(request):
    return render(request, "frontend/pages/alerts.html")

def logs_page(request):
    return render(request, "frontend/pages/logs.html")

def system_status(request):
    return render(request, "frontend/pages/system_status.html")

