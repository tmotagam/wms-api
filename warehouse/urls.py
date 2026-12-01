"""
Warehouse URL routes.

GET  /api/warehouse/locations/      — 5×5 grid with pallet data
POST /api/warehouse/load/           — load a pallet
POST /api/warehouse/unload/<label>/ — unload a pallet
"""
from django.urls import path
from .views import location_list, load_pallet, unload_pallet

urlpatterns = [
    path('locations/', location_list, name='location-list'),
    path('load/', load_pallet, name='load-pallet'),
    path('unload/<str:label>/', unload_pallet, name='unload-pallet'),
]
