"""
seed_demo — Idempotent management command to populate the database with:

1. Three demo user accounts (admin, auditor, technician) reading credentials
   from EVAL_* environment variables for the evaluator, with sensible fallbacks
   for local development.
2. 25 StorageLocation records forming the 5×5 grid (A1–E5) with A1 as the
   transfer point.
3. A single Shuttle record (SH-001, idle, 85% battery).
4. Sample pallets loaded into several storage locations.
5. 7 days of historical OccupancySnapshot records for the auditor dashboard.
6. OperationLog entries for the sample load operations.

Idempotency guarantees:
  - Uses update_or_create / get_or_create so running the command multiple times
    will NOT duplicate data or crash.
  - Existing non-demo data is preserved.
"""
import os
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from accounts.models import User
from dashboard.models import OccupancySnapshot
from shuttle.models import Shuttle
from warehouse.models import OperationLog, Pallet, StorageLocation


# Columns A–E, rows 1–5
COLUMNS = ['A', 'B', 'C', 'D', 'E']
ROWS = [1, 2, 3, 4, 5]

# Sample pallets to seed (location_label, pallet_number, barcode, item_name, qty)
SAMPLE_PALLETS = [
    ('B1', 'PLT-1001', 'BC-900001', 'Steel Bearings', 150),
    ('C2', 'PLT-1002', 'BC-900002', 'Copper Wire Spools', 80),
    ('D3', 'PLT-1003', 'BC-900003', 'Aluminium Sheets', 200),
    ('A3', 'PLT-1004', 'BC-900004', 'Rubber Gaskets', 500),
    ('E1', 'PLT-1005', 'BC-900005', 'PVC Pipes', 60),
    ('B4', 'PLT-1006', 'BC-900006', 'Circuit Boards', 300),
    ('D5', 'PLT-1007', 'BC-900007', 'Glass Panels', 40),
    ('C4', 'PLT-1008', 'BC-900008', 'Nylon Bolts', 1000),
]

# 7 days of synthetic occupancy history (occupied counts)
HISTORY_OCCUPIED = [5, 6, 7, 6, 8, 7, 8]


class Command(BaseCommand):
    help = 'Seed demo accounts, warehouse grid, sample pallets, shuttle, and 7-day history.'

    def handle(self, *args, **options):
        self._seed_users()
        self._seed_locations()
        admin_user = User.objects.get(username=os.environ.get('EVAL_ADMIN_USERNAME', 'demo_admin'))
        self._seed_shuttle()
        self._seed_pallets(admin_user)
        self._seed_history()
        self.stdout.write(self.style.SUCCESS('✔ seed_demo completed successfully.'))

    # --------------------------------------------------------------------- #
    # Demo users
    # --------------------------------------------------------------------- #
    def _seed_users(self):
        """Create or update the three demo accounts from EVAL_* env vars."""
        demo_accounts = [
            {
                'username': os.environ.get('EVAL_ADMIN_USERNAME', 'demo_admin'),
                'password': os.environ.get('EVAL_ADMIN_PASSWORD', 'admin_placeholder_12'),
                'role': 'admin',
            },
            {
                'username': os.environ.get('EVAL_AUDITOR_USERNAME', 'demo_auditor'),
                'password': os.environ.get('EVAL_AUDITOR_PASSWORD', 'auditor_placeholder_12'),
                'role': 'auditor',
            },
            {
                'username': os.environ.get('EVAL_TECHNICIAN_USERNAME', 'demo_technician'),
                'password': os.environ.get('EVAL_TECHNICIAN_PASSWORD', 'technician_placeholder_12'),
                'role': 'technician',
            },
        ]

        for acct in demo_accounts:
            user, created = User.objects.update_or_create(
                username=acct['username'],
                defaults={
                    'role': acct['role'],
                    'is_active': True,
                    'is_staff': acct['role'] == 'admin',
                    'is_superuser': acct['role'] == 'admin',
                },
            )
            # Always reset the password so EVAL_* values are authoritative
            user.set_password(acct['password'])
            user.save()
            action = 'Created' if created else 'Updated'
            self.stdout.write(f'  {action} user: {user.username} ({user.role})')

    # --------------------------------------------------------------------- #
    # 5×5 Storage Grid
    # --------------------------------------------------------------------- #
    def _seed_locations(self):
        """Create all 25 StorageLocation records (A1–E5) if they don't exist."""
        created_count = 0
        for col in COLUMNS:
            for row in ROWS:
                label = f'{col}{row}'
                _, created = StorageLocation.objects.get_or_create(
                    label=label,
                    defaults={'is_transfer_point': label == 'A1'},
                )
                if created:
                    created_count += 1
        self.stdout.write(f'  Locations: {created_count} created (25 total)')

    # --------------------------------------------------------------------- #
    # Shuttle
    # --------------------------------------------------------------------- #
    def _seed_shuttle(self):
        """Create or update the single shuttle record."""
        shuttle, created = Shuttle.objects.update_or_create(
            identifier='SH-001',
            defaults={'status': 'idle', 'battery_percentage': 85},
        )
        action = 'Created' if created else 'Updated'
        self.stdout.write(f'  {action} shuttle: {shuttle.identifier}')

    # --------------------------------------------------------------------- #
    # Sample pallets
    # --------------------------------------------------------------------- #
    def _seed_pallets(self, performed_by):
        """
        Load sample pallets into storage locations.
        Skips any pallet whose pallet_number is already in stock (idempotent).
        """
        loaded = 0
        for loc_label, pallet_num, barcode, item, qty in SAMPLE_PALLETS:
            # Skip if this pallet is already in stock
            if Pallet.objects.filter(pallet_number=pallet_num, is_in_stock=True).exists():
                continue

            location = StorageLocation.objects.get(label=loc_label)

            # Skip if the location is already occupied
            if hasattr(location, 'pallet') and location.pallet is not None:
                try:
                    _ = location.pallet
                    continue
                except Pallet.DoesNotExist:
                    pass

            pallet = Pallet.objects.create(
                pallet_number=pallet_num,
                barcode=barcode,
                item_name=item,
                quantity=qty,
                location=location,
                is_in_stock=True,
            )

            OperationLog.objects.create(
                operation_type='load',
                pallet=pallet,
                from_location='A1',
                to_location=loc_label,
                performed_by=performed_by,
            )
            loaded += 1

        self.stdout.write(f'  Pallets loaded: {loaded} (of {len(SAMPLE_PALLETS)} defined)')

    # --------------------------------------------------------------------- #
    # 7-day occupancy history
    # --------------------------------------------------------------------- #
    def _seed_history(self):
        """
        Seed 7 OccupancySnapshot records for the past 7 days.
        Uses update_or_create so re-running does not duplicate rows.
        Each entry represents the end-of-day (23:59) occupancy snapshot.
        """
        today = date.today()
        created_count = 0
        for i, occupied in enumerate(HISTORY_OCCUPIED):
            snapshot_date = today - timedelta(days=7 - i)
            _, created = OccupancySnapshot.objects.update_or_create(
                date=snapshot_date,
                defaults={
                    'occupied_count': occupied,
                    'free_count': 24 - occupied,
                },
            )
            if created:
                created_count += 1
        self.stdout.write(f'  Occupancy snapshots: {created_count} created (7 total)')
