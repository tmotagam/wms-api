"""
Auth URL routes.

POST /api/auth/login/   — SimpleJWT's TokenObtainPairView
POST /api/auth/refresh/ — SimpleJWT's TokenRefreshView
GET  /api/auth/me/      — current_user view
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views_auth import current_user

urlpatterns = [
    path('login/', TokenObtainPairView.as_view(), name='token-obtain'),
    path('refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('me/', current_user, name='current-user'),
]
