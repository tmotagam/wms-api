"""Dashboard serializers for occupancy stats and historical snapshots."""
from rest_framework import serializers
from .models import OccupancySnapshot


class OccupancySnapshotSerializer(serializers.ModelSerializer):
    """Matches the frontend's OccupancySnapshot TypeScript interface."""

    class Meta:
        model = OccupancySnapshot
        fields = ['id', 'date', 'occupied_count', 'free_count', 'recorded_at']


class CurrentOccupancySerializer(serializers.Serializer):
    """
    Matches the frontend's CurrentOccupancyStats TypeScript interface.
    Computed live from the StorageLocation table, not from snapshots.
    """
    occupied_count = serializers.IntegerField()
    free_count = serializers.IntegerField()
    total_storage = serializers.IntegerField()
