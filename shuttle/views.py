"""
Shuttle status view — returns the single DB-backed shuttle record.

Endpoint:
  GET /api/shuttle/ — accessible to all authenticated roles
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Shuttle
from .serializers import ShuttleSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def shuttle_status(request):
    """
    GET /api/shuttle/
    Returns the first (and only) shuttle record.
    If none exists (seed_demo not run), returns a 404.
    """
    shuttle = Shuttle.objects.first()
    if shuttle is None:
        return Response(
            {'detail': 'No shuttle configured. Run seed_demo.'},
            status=404,
        )
    serializer = ShuttleSerializer(shuttle)
    return Response(serializer.data)
