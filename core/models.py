from decimal import Decimal

from django.db import models


class Room(models.Model):
    number = models.CharField(max_length=10, unique=True)
    room_type = models.CharField(max_length=40)
    capacity = models.PositiveIntegerField(default=2)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"{self.number} - {self.room_type}"


class Booking(models.Model):
    STATUS = [("confirmed", "Confirmed"), ("cancelled", "Cancelled")]
    reference = models.CharField(max_length=12, unique=True)
    guest = models.CharField(max_length=80)
    email = models.EmailField()
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="bookings")
    check_in = models.DateField()
    check_out = models.DateField()
    guests = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=10, choices=STATUS, default="confirmed")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["check_in", "room__number"]

    def nights(self):
        return (self.check_out - self.check_in).days

    def total(self):
        return self.nights() * self.room.price