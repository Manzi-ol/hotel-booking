from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("book/<int:room_id>", views.book, name="book"),
    path("bookings", views.booking_list, name="bookings"),
    path("bookings/<str:reference>", views.booking_detail, name="booking"),
    path("bookings/<str:reference>/cancel", views.cancel, name="cancel"),
    path("bookings/<str:reference>/delete", views.remove, name="delete"),
]