from django.contrib import admin
from .models import StorageLocation, Pallet, OperationLog


@admin.register(StorageLocation)
class StorageLocationAdmin(admin.ModelAdmin):
    list_display = ('label', 'is_transfer_point')


@admin.register(Pallet)
class PalletAdmin(admin.ModelAdmin):
    list_display = ('pallet_number', 'item_name', 'quantity', 'location', 'is_in_stock')
    list_filter = ('is_in_stock',)


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ('operation_type', 'pallet', 'performed_by', 'performed_at')
    list_filter = ('operation_type',)
