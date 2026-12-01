"""
Dashboard model — daily occupancy snapshots for the auditor 7-day history.

Each row represents the occupied/free storage counts at the end of that
calendar day (23:59 UTC). Seeded with 7 days of synthetic history by seed_demo.
"""
from django.db import models


class OccupancySnapshot(models.Model):
    """
    One day's occupancy record for the auditor dashboard.
    'occupied_count + free_count' should always equal 24 (the number of storage locations).
    """
    date = models.DateField(unique=True)
    occupied_count = models.IntegerField()
    free_count = models.IntegerField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f'{self.date}: {self.occupied_count} occupied, {self.free_count} free'
