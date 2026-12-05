from datetime import date, timedelta

from .models import Booking, Room

ROOMS = [
    ("101", "Single", 1, "89.00"),
    ("102", "Double", 2, "129.00"),
    ("103", "Twin", 2, "129.00"),
    ("201", "Family", 4, "189.00"),
    ("202", "Suite", 4, "249.00"),
    ("301", "Penthouse", 6, "399.00"),
]


def seed():
    """Create demo rooms once. Safe to call on every request."""
    if Room.objects.exists():
        return False
    rooms = [Room.objects.create(number=number, room_type=kind, capacity=capacity, price=price)
             for number, kind, capacity, price in ROOMS]
    today = date.today()
    Booking.objects.create(reference="BKDEMO01", guest="Grace Hopper", email="grace@example.com",
                           room=rooms[1], check_in=today + timedelta(days=3),
                           check_out=today + timedelta(days=5), guests=2)
    Booking.objects.create(reference="BKDEMO02", guest="Alan Turing", email="alan@example.com",
                           room=rooms[3], check_in=today + timedelta(days=1),
                           check_out=today + timedelta(days=2), guests=3)
    return True