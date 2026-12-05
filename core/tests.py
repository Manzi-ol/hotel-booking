from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase

from .models import Booking, Room
from .seed import seed

TODAY = date.today()


class HotelTests(TestCase):
    def setUp(self):
        self.room = Room.objects.create(number="101", room_type="Double", capacity=2, price="120.00")
        self.big = Room.objects.create(number="201", room_type="Family", capacity=4, price="200.00")

    def post(self, **overrides):
        data = {"guest": "Ada", "email": "ada@example.com",
                "check_in": str(TODAY + timedelta(days=2)),
                "check_out": str(TODAY + timedelta(days=4)), "guests": "2"}
        data.update(overrides)
        return self.client.post(f"/book/{self.room.id}", data)

    def test_search_lists_available_rooms(self):
        body = self.client.get("/").content.decode()
        self.assertIn("101", body)
        self.assertIn("120.00", body)

    def test_search_hides_room_with_overlapping_booking(self):
        Booking.objects.create(reference="BKA", guest="Grace", email="g@example.com",
                               room=self.room, check_in=TODAY + timedelta(days=2),
                               check_out=TODAY + timedelta(days=4), guests=2)
        params = {"check_in": TODAY + timedelta(days=3), "check_out": TODAY + timedelta(days=5)}
        body = self.client.get("/", params).content.decode()
        self.assertNotIn("Room 101", body)
        self.assertIn("Room 201", body)

    def test_booking_creates_reference_and_total(self):
        response = self.post()
        self.assertEqual(response.status_code, 302)
        booking = Booking.objects.get()
        self.assertTrue(booking.reference.startswith("BK"))
        self.assertEqual(booking.nights(), 2)
        self.assertEqual(booking.total(), Decimal("240.00"))
        self.assertIn("Ada", self.client.get(response.url).content.decode())

    def test_overlap_and_capacity_are_rejected(self):
        self.post()
        self.post(guest="Bob", email="bob@example.com")
        self.assertEqual(Booking.objects.count(), 1)
        self.post(guests="3")
        self.assertEqual(Booking.objects.count(), 1)

    def test_invalid_dates_and_email_are_rejected(self):
        self.post(check_out=str(TODAY))
        self.post(email="not-an-email")
        self.post(check_in=str(TODAY - timedelta(days=1)))
        self.assertEqual(Booking.objects.count(), 0)

    def test_cancel_frees_room_and_delete_removes(self):
        self.post()
        booking = Booking.objects.get()
        self.client.post(f"/bookings/{booking.reference}/cancel")
        booking.refresh_from_db()
        self.assertEqual(booking.status, "cancelled")
        params = {"check_in": TODAY + timedelta(days=2), "check_out": TODAY + timedelta(days=4)}
        self.assertIn("101", self.client.get("/", params).content.decode())
        self.client.post(f"/bookings/{booking.reference}/delete")
        self.assertEqual(Booking.objects.count(), 0)

    def test_seed_is_idempotent(self):
        Booking.objects.all().delete()
        Room.objects.all().delete()
        self.assertTrue(seed())
        count = Room.objects.count()
        self.assertFalse(seed())
        self.assertEqual(Room.objects.count(), count)
        self.assertEqual(Booking.objects.count(), 2)