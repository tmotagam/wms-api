"""
Auditor dashboard views — current occupancy, 7-day history, and pallet list.

All endpoints require admin or auditor role.

Endpoints:
  GET /api/dashboard/current/ — live occupied/free counts
  GET /api/dashboard/history/ — past 7 days of occupancy snapshots
  GET /api/dashboard/pallets/ — all in-stock pallets with location labels
"""
from datetime import timedelta

from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from accounts.permissions import IsAdminOrAuditor
from warehouse.models import Pallet, StorageLocation
from warehouse.serializers import PalletSerializer
from .models import OccupancySnapshot
from .serializers import CurrentOccupancySerializer, OccupancySnapshotSerializer


@api_view(['GET'])
@permission_classes([IsAdminOrAuditor])
def current_occupancy(request):
    """
    GET /api/dashboard/current/
    Computes live occupancy from the StorageLocation table.
    Total storage is always 24 (25 locations minus A1 transfer point).
    """
    total_storage = StorageLocation.objects.filter(is_transfer_point=False).count()
    # Count locations that have a linked pallet
    occupied = Pallet.objects.filter(is_in_stock=True, location__isnull=False).count()
    free = total_storage - occupied

    data = {
        'occupied_count': occupied,
        'free_count': free,
        'total_storage': total_storage,
    }
    serializer = CurrentOccupancySerializer(data)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminOrAuditor])
def occupancy_history(request):
    """
    GET /api/dashboard/history/
    Returns the past 7 days of OccupancySnapshot records.
    These are seeded by seed_demo with synthetic end-of-day counts.
    """
    seven_days_ago = timezone.now().date() - timedelta(days=7)
    snapshots = OccupancySnapshot.objects.filter(date__gte=seven_days_ago).order_by('date')
    serializer = OccupancySnapshotSerializer(snapshots, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAdminOrAuditor])
def dashboard_pallets(request):
    """
    GET /api/dashboard/pallets/
    Returns all in-stock pallets with their location labels for the
    auditor's searchable pallet inspection table.
    """
    pallets = Pallet.objects.filter(is_in_stock=True).select_related('location')
    serializer = PalletSerializer(pallets, many=True)
    return Response(serializer.data)
