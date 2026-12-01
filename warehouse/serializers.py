"""
Warehouse serializers — transform StorageLocation and Pallet model instances
into the JSON shapes expected by the React frontend.
"""
from rest_framework import serializers
from .models import Pallet, StorageLocation


class PalletSerializer(serializers.ModelSerializer):
    """
    Pallet representation matching the frontend's TypeScript `Pallet` interface.
    Includes 'location_label' so the auditor pallet table can show where each
    pallet is stored without a nested location object.
    """
    location_label = serializers.CharField(source='location.label', read_only=True, default=None)

    class Meta:
        model = Pallet
        fields = [
            'id', 'pallet_number', 'barcode', 'item_name',
            'quantity', 'loaded_at', 'location_label',
        ]


class StorageLocationSerializer(serializers.ModelSerializer):
    """
    Location with its nested pallet (or null).
    Matches the frontend's `StorageLocation` interface:
      { id, label, is_transfer_point, pallet: Pallet | null }
    """
    pallet = PalletSerializer(read_only=True)

    class Meta:
        model = StorageLocation
        fields = ['id', 'label', 'is_transfer_point', 'pallet']


class LoadPalletSerializer(serializers.Serializer):
    """
    Validates the Load Pallet request body.
    Matches the frontend's `LoadPalletPayload`:
      { pallet_number, barcode, item_name, quantity, destination }
    """
    pallet_number = serializers.CharField(max_length=50)
    barcode = serializers.CharField(max_length=100)
    item_name = serializers.CharField(max_length=200)
    quantity = serializers.IntegerField(min_value=1)
    destination = serializers.CharField(max_length=2)
