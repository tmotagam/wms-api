from django.contrib import admin
from .models import Shuttle


@admin.register(Shuttle)
class ShuttleAdmin(admin.ModelAdmin):
    list_display = ('identifier', 'status', 'battery_percentage')
