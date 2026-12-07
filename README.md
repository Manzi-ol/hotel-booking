# Hotel Booking

> Project #72 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

Search rooms by date and party size, book in seconds, and manage reservations
from a reception desk view.

## Features

- Availability search that excludes overlapping confirmed bookings
- Capacity and price-per-night filtering
- Booking form with date, guest and email validation
- Unique booking references such as `BK7K2M9Q`
- Reception list with cancel and delete actions
- Cancelling instantly frees the room for new dates
- Demo rooms and reservations seeded on first run

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate --run-syncdb
python manage.py runserver
```

App: http://127.0.0.1:8000

## Test

```bash
python manage.py test -v 2
```

## Structure

| Path | Purpose |
|------|---------|
| `core/models.py` | Room and Booking models |
| `core/views.py` | Search, booking, cancel, delete |
| `core/seed.py` | Demo rooms and reservations |
| `templates/` | Search, booking, list and detail pages |
| `core/tests.py` | Availability and validation tests |

## Overlap rule

A room is unavailable when a confirmed booking satisfies both conditions:

```python
bookings__check_in__lt=check_out, bookings__check_out__gt=check_in
```

This treats a check-out day as free for the next guest.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/hotel-booking)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t hotel-booking .
docker run -p 8000:8000 -e PORT=8000 hotel-booking
```

Static hosting: https://manzi-ol.github.io/
