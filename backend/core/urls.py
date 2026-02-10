from django.contrib import admin
from django.urls import path, include
from core import views

urlpatterns = [
    path('', views.home, name='home'),

    # Frontend pages
    path('dashboard/', views.dashboard, name='dashboard'),
    path('alerts/', views.alerts_page, name='alerts'),
    path('logs/', views.logs_page, name='logs'),
    path('system-status/', views.system_status, name='system_status'),

    # Admin & APIs
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]

