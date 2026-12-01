"""
Root URL configuration for the Warehouse Management System API.

Routes:
  /health/          — unauthenticated health check for the evaluator
  /api/auth/        — JWT login and current-user profile
  /api/warehouse/   — storage locations, load, and unload operations
  /api/shuttle/     — shuttle status (DB-backed)
  /api/dashboard/   — auditor occupancy stats and history
"""
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(request):
    """Return 200 OK without authentication so the evaluator can confirm readiness."""
    return JsonResponse({'status': 'ok'})


urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls_auth')),
    path('api/warehouse/', include('warehouse.urls')),
    path('api/shuttle/', include('shuttle.urls')),
    path('api/dashboard/', include('dashboard.urls')),
]
