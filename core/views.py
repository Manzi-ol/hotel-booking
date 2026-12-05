import secrets
from datetime import date, timedelta

from django.core.validators import validate_email
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Booking, Room
from .seed import seed

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _parse(value):
    try:
        return date.fromisoformat(value or "")
    except (TypeError, ValueError):
        return None


def _free(room, check_in, check_out):
    return not room.bookings.filter(status="confirmed", check_in__lt=check_out,
                                    check_out__gt=check_in).exists()


def _available(check_in, check_out, guests):
    return (Room.objects.filter(active=True, capacity__gte=guests)
            .exclude(bookings__status="confirmed", bookings__check_in__lt=check_out,
                     bookings__check_out__gt=check_in))


def _reference():
    while True:
        code = "BK" + "".join(secrets.choice(ALPHABET) for _ in range(6))
        if not Booking.objects.filter(reference=code).exists():
            return code


def home(request):
    seed()
    today = date.today()
    check_in = _parse(request.GET.get("check_in")) or today
    check_out = _parse(request.GET.get("check_out")) or check_in + timedelta(days=1)
    try:
        guests = int(request.GET.get("guests") or 2)
    except ValueError:
        guests = 2
    error = ""
    if check_out <= check_in:
        error = "Check-out must be after check-in"
    elif check_in < today:
        error = "Check-in cannot be in the past"
    rooms = [] if error else _available(check_in, check_out, guests)
    return render(request, "home.html", {"rooms": rooms, "check_in": check_in,
                                         "check_out": check_out, "guests": guests, "error": error})


def book(request, room_id):
    seed()
    room = get_object_or_404(Room, pk=room_id, active=True)
    check_in = _parse(request.POST.get("check_in") or request.GET.get("check_in"))
    check_out = _parse(request.POST.get("check_out") or request.GET.get("check_out"))
    check_in = check_in or date.today()
    check_out = check_out or check_in + timedelta(days=1)
    try:
        guests = int(request.POST.get("guests") or request.GET.get("guests") or 1)
    except ValueError:
        guests = 1
    error = ""
    if request.method == "POST":
        guest = (request.POST.get("guest") or "").strip()
        email = (request.POST.get("email") or "").strip()
        try:
            validate_email(email)
            email_ok = True
        except Exception:
            email_ok = False
        if not guest:
            error = "Please enter the guest name"
        elif not email_ok:
            error = "Please enter a valid email address"
        elif check_in < date.today():
            error = "Check-in cannot be in the past"
        elif check_out <= check_in:
            error = "Check-out must be after check-in"
        elif not 1 <= guests <= room.capacity:
            error = f"This room sleeps up to {room.capacity} guests"
        elif not _free(room, check_in, check_out):
            error = "This room is already booked for those dates"
        else:
            booking = Booking.objects.create(reference=_reference(), guest=guest, email=email,
                                             room=room, check_in=check_in,
                                             check_out=check_out, guests=guests)
            return redirect(f"/bookings/{booking.reference}")
    nights = max((check_out - check_in).days, 0)
    return render(request, "book.html", {"room": room, "check_in": check_in, "check_out": check_out,
                                         "guests": guests, "nights": nights,
                                         "total": nights * room.price, "error": error})


def booking_list(request):
    bookings = Booking.objects.select_related("room")
    return render(request, "bookings.html", {"bookings": bookings})


def booking_detail(request, reference):
    booking = get_object_or_404(Booking.objects.select_related("room"), reference=reference)
    return render(request, "booking.html", {"booking": booking})


def cancel(request, reference):
    booking = get_object_or_404(Booking, reference=reference)
    if booking.status == "confirmed":
        booking.status = "cancelled"
        booking.save(update_fields=["status"])
    return redirect(f"/bookings/{reference}")


def remove(request, reference):
    get_object_or_404(Booking, reference=reference).delete()
    return redirect("/bookings")