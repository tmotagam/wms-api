"""
Shuttle model — a single DB-backed record representing the warehouse shuttle.

Stores identifier, operational status, and battery percentage.
No real-time simulation or hardware communication required.
"""
from django.db import models


class Shuttle(models.Model):
    """
    The warehouse shuttle that transfers pallets between A1 and storage locations.
    Seeded once by seed_demo; all roles can view it.
    """
    identifier = models.CharField(max_length=20, unique=True)
    STATUS_CHOICES = [
        ('idle', 'Idle'),
        ('active', 'Active'),
        ('maintenance', 'Maintenance'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='idle')
    battery_percentage = models.IntegerField(default=100)

    def __str__(self):
        return f'{self.identifier} ({self.status}, {self.battery_percentage}%)'
