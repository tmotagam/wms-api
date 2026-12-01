"""Shuttle serializer — matches the frontend's ShuttleInfo TypeScript interface."""
from rest_framework import serializers
from .models import Shuttle


class ShuttleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shuttle
        fields = ['id', 'identifier', 'status', 'battery_percentage']
