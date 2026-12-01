from django.contrib import admin
from .models import OccupancySnapshot


@admin.register(OccupancySnapshot)
class OccupancySnapshotAdmin(admin.ModelAdmin):
    list_display = ('date', 'occupied_count', 'free_count')
