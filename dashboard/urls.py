"""
Auditor dashboard URL routes.

GET /api/dashboard/current/ — live occupancy stats
GET /api/dashboard/history/ — 7-day history table
GET /api/dashboard/pallets/ — in-stock pallet list
"""
from django.urls import path
from .views import current_occupancy, dashboard_pallets, occupancy_history

urlpatterns = [
    path('current/', current_occupancy, name='dashboard-current'),
    path('history/', occupancy_history, name='dashboard-history'),
    path('pallets/', dashboard_pallets, name='dashboard-pallets'),
]
