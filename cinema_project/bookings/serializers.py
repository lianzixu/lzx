from rest_framework import serializers
from .models import Movie, Cinema, Screening, Booking
from datetime import datetime


class MovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = '__all__'


class CinemaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cinema
        fields = '__all__'


class ScreeningSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='movie.title', read_only=True)
    cinema_name = serializers.CharField(source='cinema.name', read_only=True)

    class Meta:
        model = Screening
        fields = '__all__'

    def validate_screening_time(self, value):
        """Validate screening time"""
        if value < datetime.now().replace(tzinfo=value.tzinfo):
            raise serializers.ValidationError("Screening time cannot be in the past")
        return value

    def validate_price(self, value):
        """Validate price"""
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0")
        return value

    def validate_available_seats(self, value):
        """Validate available seats"""
        if value < 0:
            raise serializers.ValidationError("Available seats cannot be negative")
        return value


class BookingSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='screening.movie.title', read_only=True)
    cinema_name = serializers.CharField(source='screening.cinema.name', read_only=True)
    screening_time = serializers.DateTimeField(source='screening.screening_time', read_only=True)

    class Meta:
        model = Booking
        fields = '__all__'
        read_only_fields = ['booking_time', 'total_amount']

    def validate_seat_count(self, value):
        """Validate seat count"""
        if value <= 0:
            raise serializers.ValidationError("Seat count must be greater than 0")
        return value

    def validate(self, data):
        """Validate booking logic"""
        screening = data.get('screening')
        seat_count = data.get('seat_count')

        if screening and seat_count:
            if seat_count > screening.available_seats:
                raise serializers.ValidationError(
                    f"Not enough seats remaining. Current available seats: {screening.available_seats}"
                )

        return data