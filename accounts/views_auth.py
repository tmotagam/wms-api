"""
Auth views — JWT login/refresh and current-user profile.

Endpoints:
  POST /api/auth/login/    — obtain JWT access + refresh tokens (SimpleJWT)
  POST /api/auth/refresh/  — refresh an expired access token (SimpleJWT)
  GET  /api/auth/me/       — return the authenticated user's profile + role
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .serializers import UserSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    """
    GET /api/auth/me/
    Returns the currently authenticated user's data.
    The frontend calls this on page load to restore the session from a stored JWT.
    """
    serializer = UserSerializer(request.user)
    return Response(serializer.data)
