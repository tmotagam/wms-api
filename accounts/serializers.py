"""
Serializers for the accounts app.

UserSerializer: Read representation of a User, matching the frontend's User interface.
"""
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Read-only user representation returned by /api/auth/me/.
    Fields match the frontend's TypeScript `User` interface:
      { id, username, role, email, is_active, date_joined }
    """

    class Meta:
        model = User
        fields = ['id', 'username', 'role', 'email', 'is_active', 'date_joined']
        read_only_fields = ['id', 'date_joined']
