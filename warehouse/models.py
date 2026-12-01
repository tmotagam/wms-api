"""
Warehouse models — the core domain of the 5×5 grid warehouse.

StorageLocation: 25 fixed grid cells (A1–E5). A1 is the transfer point.
Pallet:          An item stored on the warehouse floor, linked 1:1 to a location.
OperationLog:    Audit trail of every load and unload operation.
"""
from django.conf import settings
from django.db import models


class StorageLocation(models.Model):
    """
    One cell of the 5×5 warehouse grid.
    - 'label' is the grid coordinate, e.g. 'A1', 'B3', 'E5'.
    - 'is_transfer_point' is True only for A1 — where pallets enter and exit.
    """
    label = models.CharField(max_length=2, unique=True)
    is_transfer_point = models.BooleanField(default=False)

    class Meta:
        ordering = ['label']

    def __str__(self):
        suffix = ' (Transfer Point)' if self.is_transfer_point else ''
        return f'{self.label}{suffix}'


class Pallet(models.Model):
    """
    A physical pallet stored in the warehouse.

    - 'location' is a OneToOne link to StorageLocation (null when unloaded).
    - 'is_in_stock' distinguishes active pallets from historically unloaded ones.
    - 'pallet_number' and 'barcode' must be unique among in-stock pallets
      (enforced at the application layer since partial DB unique constraints
      vary across engines).
    """
    pallet_number = models.CharField(max_length=50)
    barcode = models.CharField(max_length=100)
    item_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    location = models.OneToOneField(
        StorageLocation,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='pallet',
    )
    loaded_at = models.DateTimeField(auto_now_add=True)
    unloaded_at = models.DateTimeField(null=True, blank=True)
    is_in_stock = models.BooleanField(default=True)

    class Meta:
        ordering = ['loaded_at']

    def __str__(self):
        loc = self.location.label if self.location else 'unloaded'
        return f'{self.pallet_number} @ {loc}'


class OperationLog(models.Model):
    """
    Immutable audit record created on every load or unload action.
    Records who performed the operation, what pallet was involved,
    and the source/destination locations.
    """
    OPERATION_CHOICES = [
        ('load', 'Load'),
        ('unload', 'Unload'),
    ]
    operation_type = models.CharField(max_length=10, choices=OPERATION_CHOICES)
    pallet = models.ForeignKey(Pallet, on_delete=models.CASCADE, related_name='operations')
    from_location = models.CharField(max_length=2)
    to_location = models.CharField(max_length=2)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='operations',
    )
    performed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-performed_at']

    def __str__(self):
        return f'{self.operation_type} {self.pallet.pallet_number} by {self.performed_by.username}'
