from django.contrib import admin
from .models import Movie, Cinema, Screening, Booking

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['title', 'director', 'genre', 'release_date']
    search_fields = ['title', 'director']

@admin.register(Cinema)
class CinemaAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'phone']
    search_fields = ['name']

@admin.register(Screening)
class ScreeningAdmin(admin.ModelAdmin):
    list_display = ['movie', 'cinema', 'screening_time', 'price', 'available_seats']
    list_filter = ['screening_time', 'cinema']

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['customer_name', 'screening', 'seat_count', 'total_amount', 'status']
    list_filter = ['status', 'booking_time']