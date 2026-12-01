"""
Shuttle URL route.
GET /api/shuttle/ — single shuttle status (all authenticated roles)
"""
from django.urls import path
from .views import shuttle_status

urlpatterns = [
    path('', shuttle_status, name='shuttle-status'),
]
