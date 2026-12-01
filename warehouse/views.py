"""
Warehouse views — storage location listing, pallet loading, and unloading.

Endpoints:
  GET  /api/warehouse/locations/        — all 25 locations with nested pallet data
  POST /api/warehouse/load/             — load a pallet (technician/admin)
  POST /api/warehouse/unload/<label>/   — unload a pallet (technician/admin)
"""
from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from accounts.permissions import IsAdminOrTechnician
from .models import OperationLog, Pallet, StorageLocation
from .serializers import LoadPalletSerializer, StorageLocationSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def location_list(request):
    """
    GET /api/warehouse/locations/
    Returns all 25 grid locations with their pallet (or null).
    The frontend polls this every 5 seconds to keep the map in sync.
    Uses select_related to avoid N+1 queries on the pallet FK.
    """
    locations = StorageLocation.objects.select_related('pallet').all()
    serializer = StorageLocationSerializer(locations, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAdminOrTechnician])
def load_pallet(request):
    """
    POST /api/warehouse/load/
    Body: { pallet_number, barcode, item_name, quantity, destination }

    Business logic:
    1. Validate all required fields and quantity >= 1.
    2. Verify destination is a valid storage location (not A1 transfer point).
    3. Verify destination is currently free (no pallet assigned).
    4. Ensure pallet_number and barcode are unique among in-stock pallets.
    5. Create the Pallet record linked to the destination.
    6. Log the operation in OperationLog.
    7. Use select_for_update() to prevent race conditions when two users
       try to load into the same cell concurrently.
    """
    serializer = LoadPalletSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    with transaction.atomic():
        # Look up destination with a row lock to prevent race conditions
        try:
            location = StorageLocation.objects.select_for_update().get(
                label=data['destination'].upper()
            )
        except StorageLocation.DoesNotExist:
            return Response(
                {'detail': f"Location '{data['destination']}' does not exist."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Cannot load into the transfer point A1
        if location.is_transfer_point:
            return Response(
                {'detail': 'Cannot load a pallet directly into A1 (transfer point).'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Destination must be free
        if hasattr(location, 'pallet') and location.pallet is not None:
            try:
                # Double-check the reverse OneToOne
                _ = location.pallet
                return Response(
                    {'detail': f"Location {location.label} is already occupied."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            except Pallet.DoesNotExist:
                pass  # No pallet linked — location is free

        # Pallet number must be unique among in-stock pallets
        if Pallet.objects.filter(pallet_number=data['pallet_number'], is_in_stock=True).exists():
            return Response(
                {'detail': f"Pallet number '{data['pallet_number']}' is already in stock."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Barcode must be unique among in-stock pallets
        if Pallet.objects.filter(barcode=data['barcode'], is_in_stock=True).exists():
            return Response(
                {'detail': f"Barcode '{data['barcode']}' is already in stock."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Create the pallet and assign it to the destination
        pallet = Pallet.objects.create(
            pallet_number=data['pallet_number'],
            barcode=data['barcode'],
            item_name=data['item_name'],
            quantity=data['quantity'],
            location=location,
            is_in_stock=True,
        )

        # Log the operation: pallet enters via A1 and moves to destination
        OperationLog.objects.create(
            operation_type='load',
            pallet=pallet,
            from_location='A1',
            to_location=location.label,
            performed_by=request.user,
        )

    return Response(
        {'detail': f"Pallet {pallet.pallet_number} loaded to {location.label}."},
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([IsAdminOrTechnician])
def unload_pallet(request, label):
    """
    POST /api/warehouse/unload/<label>/

    Business logic:
    1. Verify the location exists and is not A1.
    2. Verify there is a pallet at this location.
    3. Remove the pallet from the location (set location FK to null).
    4. Mark the pallet as no longer in stock.
    5. Log the operation.
    """
    label = label.upper()

    with transaction.atomic():
        try:
            location = StorageLocation.objects.select_for_update().get(label=label)
        except StorageLocation.DoesNotExist:
            return Response(
                {'detail': f"Location '{label}' does not exist."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if location.is_transfer_point:
            return Response(
                {'detail': 'A1 is a transfer point, not a storage location.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Retrieve the pallet at this location
        try:
            pallet = location.pallet
            if pallet is None:
                raise Pallet.DoesNotExist
        except Pallet.DoesNotExist:
            return Response(
                {'detail': f"Location {label} has no pallet to unload."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Unload: remove pallet from location and mark out of stock
        pallet.location = None
        pallet.is_in_stock = False
        pallet.unloaded_at = timezone.now()
        pallet.save()

        # Log the operation: pallet returns to A1 and exits stock
        OperationLog.objects.create(
            operation_type='unload',
            pallet=pallet,
            from_location=label,
            to_location='A1',
            performed_by=request.user,
        )

    return Response(
        {'detail': f"Pallet {pallet.pallet_number} unloaded from {label} via A1."},
    )
