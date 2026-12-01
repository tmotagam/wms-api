"""
Custom User model extending Django's AbstractUser.

Adds a 'role' field that determines RBAC permissions throughout the system:
  - admin:      full access — warehouse operations, dashboard, user management.
  - auditor:    read-only — warehouse map, pallet details, shuttle status, dashboard.
  - technician: operational — warehouse map, load/unload pallets, shuttle status.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('auditor', 'Auditor'),
        ('technician', 'Technician'),
    ]
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='technician',
        help_text='Determines the user\'s access level across the application.',
    )

    class Meta:
        db_table = 'accounts_user'

    def __str__(self):
        return f'{self.username} ({self.role})'
