from django.db import models
from django.core.exceptions import ValidationError
from datetime import date, datetime


def validate_future_date(value):
    """Validate that the screening time is not in the past"""
    if value < datetime.now().replace(tzinfo=value.tzinfo):
        raise ValidationError('Screening time cannot be in the past')


def validate_positive_price(value):
    """Validate that the price must be positive"""
    if value <= 0:
        raise ValidationError('Price must be greater than 0')


class Movie(models.Model):
    """Movie model"""
    title = models.CharField(max_length=200, verbose_name="Movie Title")
    director = models.CharField(max_length=100, verbose_name="Director")
    actors = models.TextField(verbose_name="Cast")
    description = models.TextField(verbose_name="Description")
    duration = models.IntegerField(verbose_name="Duration (minutes)")
    genre = models.CharField(max_length=50, verbose_name="Genre")
    release_date = models.DateField(verbose_name="Release Date")
    poster_url = models.URLField(blank=True, verbose_name="Poster URL")

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'movies'
        verbose_name = 'Movie'
        verbose_name_plural = 'Movies'


class Cinema(models.Model):
    """Cinema model"""
    name = models.CharField(max_length=100, verbose_name="Cinema Name")
    address = models.TextField(verbose_name="Address")
    phone = models.CharField(max_length=20, verbose_name="Contact Phone")
    total_halls = models.IntegerField(default=1, verbose_name="Number of Halls")

    def __str__(self):
        return self.name

    class Meta:
        db_table = 'cinemas'
        verbose_name = 'Cinema'
        verbose_name_plural = 'Cinemas'


class Screening(models.Model):
    """Screening session model"""
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, verbose_name="Movie")
    cinema = models.ForeignKey(Cinema, on_delete=models.CASCADE, verbose_name="Cinema")
    hall_number = models.IntegerField(verbose_name="Hall Number")
    screening_time = models.DateTimeField(
        verbose_name="Screening Time",
        validators=[validate_future_date]
    )
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        verbose_name="Ticket Price",
        validators=[validate_positive_price]
    )
    total_seats = models.IntegerField(verbose_name="Total Seats")
    available_seats = models.IntegerField(verbose_name="Available Seats")

    def __str__(self):
        return f"{self.movie.title} - {self.cinema.name} - {self.screening_time}"

    class Meta:
        db_table = 'screenings'
        verbose_name = 'Screening Session'
        verbose_name_plural = 'Screening Sessions'
        ordering = ['screening_time']


class Booking(models.Model):
    """Booking record model"""
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    screening = models.ForeignKey(Screening, on_delete=models.CASCADE, verbose_name="Screening")
    customer_name = models.CharField(max_length=100, verbose_name="Customer Name")
    customer_phone = models.CharField(max_length=20, verbose_name="Customer Phone")
    customer_email = models.EmailField(verbose_name="Customer Email")
    seat_count = models.IntegerField(verbose_name="Number of Seats")
    total_amount = models.DecimalField(max_digits=8, decimal_places=2, verbose_name="Total Amount")
    booking_time = models.DateTimeField(auto_now_add=True, verbose_name="Booking Time")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='confirmed',
        verbose_name="Status"
    )

    def __str__(self):
        return f"{self.customer_name} - {self.screening.movie.title}"

    class Meta:
        db_table = 'bookings'
        verbose_name = 'Booking Record'
        verbose_name_plural = 'Booking Records'
        ordering = ['-booking_time']