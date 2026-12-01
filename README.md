# Warehouse Management System — API (Django REST Framework)

Backend API for the WMS, serving the React + TypeScript frontend.

## Supported Python Version

- **Python 3.11+**

## Local Setup

```bash
cd warehouse-api
python -m venv venv

# Activate virtual environment:
# Windows:    venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000 --noreload
```

## Environment Variables

See [`.env.example`](./.env.example) for all available variables.

| Variable | Purpose | Default |
|---|---|---|
| `SQLITE_PATH` | Path to the SQLite database file | `db.sqlite3` |
| `DJANGO_SECRET_KEY` | Django secret key | Dev fallback (change in production) |
| `DJANGO_DEBUG` | Enable debug mode | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts | `127.0.0.1,localhost` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated CORS origins | `http://localhost:5173` |
| `EVAL_ADMIN_USERNAME` / `EVAL_ADMIN_PASSWORD` | Demo admin credentials | `demo_admin` / placeholder |
| `EVAL_AUDITOR_USERNAME` / `EVAL_AUDITOR_PASSWORD` | Demo auditor credentials | `demo_auditor` / placeholder |
| `EVAL_TECHNICIAN_USERNAME` / `EVAL_TECHNICIAN_PASSWORD` | Demo technician credentials | `demo_technician` / placeholder |

## Seed Data (`seed_demo`)

The custom management command `python manage.py seed_demo`:

1. Creates or updates three demo users from `EVAL_*` environment variables.
2. Creates the 25 storage locations (A1–E5), marking A1 as the transfer point.
3. Creates one shuttle record (SH-001, idle, 85% battery).
4. Loads 8 sample pallets into various storage locations.
5. Seeds 7 days of occupancy history snapshots.

**Idempotent**: Running it multiple times will not duplicate data.

## API Endpoints

### Auth
| Method | Path | Description | Access |
|---|---|---|---|
| POST | `/api/auth/login/` | Obtain JWT tokens | Public |
| POST | `/api/auth/refresh/` | Refresh access token | Public (with refresh token) |
| GET | `/api/auth/me/` | Current user profile | Authenticated |

### Warehouse
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/api/warehouse/locations/` | All 25 locations + pallets | Authenticated |
| POST | `/api/warehouse/load/` | Load pallet | Admin, Technician |
| POST | `/api/warehouse/unload/<label>/` | Unload pallet | Admin, Technician |

### Shuttle
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/api/shuttle/` | Shuttle status | Authenticated |

### Dashboard
| Method | Path | Description | Access |
|---|---|---|---|
| GET | `/api/dashboard/current/` | Live occupancy stats | Admin, Auditor |
| GET | `/api/dashboard/history/` | 7-day history | Admin, Auditor |
| GET | `/api/dashboard/pallets/` | In-stock pallet list | Admin, Auditor |

### Health Check
| Method | Path | Description |
|---|---|---|
| GET | `/health/` | Returns `{"status": "ok"}` (no auth) |

## Database

- **Local evaluation**: SQLite (via `SQLITE_PATH`).
- **Hosted deployment**: PostgreSQL (add `psycopg2-binary` and `dj-database-url`).
