from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
from .models import Movie, Cinema, Screening, Booking
from .serializers import (
    MovieSerializer,
    CinemaSerializer,
    ScreeningSerializer,
    BookingSerializer
)
from .file_operations import BookingFileManager


class CustomPagination(PageNumberPagination):
    """Custom paginator"""
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


# Movie-related views
@api_view(['GET'])
def movie_list(request):
    """Get movie list"""
    try:
        paginator = CustomPagination()
        movies = Movie.objects.all().order_by('-release_date')
        result_page = paginator.paginate_queryset(movies, request)
        serializer = MovieSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
    except Exception as e:
        return Response(
            {'error': f'Failed to retrieve movie list: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def movie_detail(request, movie_id):
    """Get movie details"""
    try:
        movie = Movie.objects.get(id=movie_id)
        serializer = MovieSerializer(movie)
        return Response(serializer.data)
    except Movie.DoesNotExist:
        return Response(
            {'error': 'Movie does not exist'},
            status=status.HTTP_404_NOT_FOUND
        )


# Cinema-related views
@api_view(['GET'])
def cinema_list(request):
    """Get cinema list"""
    try:
        paginator = CustomPagination()
        cinemas = Cinema.objects.all().order_by('name')
        result_page = paginator.paginate_queryset(cinemas, request)
        serializer = CinemaSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
    except Exception as e:
        return Response(
            {'error': f'Failed to retrieve cinema list: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Screening-related views
@api_view(['GET'])
def screening_list(request):
    """Get screening list"""
    try:
        paginator = CustomPagination()
        screenings = Screening.objects.select_related('movie', 'cinema').order_by('screening_time')
        result_page = paginator.paginate_queryset(screenings, request)
        serializer = ScreeningSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
    except Exception as e:
        return Response(
            {'error': f'Failed to retrieve screening list: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def screening_detail(request, screening_id):
    """Get screening details"""
    try:
        screening = Screening.objects.get(id=screening_id)
        serializer = ScreeningSerializer(screening)
        return Response(serializer.data)
    except Screening.DoesNotExist:
        return Response(
            {'error': 'Screening does not exist'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def screening_search(request):
    """Search screenings"""
    try:
        movie_id = request.GET.get('movie_id')
        cinema_id = request.GET.get('cinema_id')
        date = request.GET.get('date')

        screenings = Screening.objects.select_related('movie', 'cinema')

        if movie_id:
            screenings = screenings.filter(movie_id=movie_id)
        if cinema_id:
            screenings = screenings.filter(cinema_id=cinema_id)
        if date:
            screenings = screenings.filter(screening_time__date=date)

        screenings = screenings.order_by('screening_time')

        paginator = CustomPagination()
        result_page = paginator.paginate_queryset(screenings, request)
        serializer = ScreeningSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)

    except Exception as e:
        return Response(
            {'error': f'Failed to search screenings: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Booking-related views
@api_view(['GET'])
def booking_list(request):
    """Get booking records"""
    try:
        paginator = CustomPagination()
        bookings = Booking.objects.select_related('screening__movie', 'screening__cinema').order_by('-booking_time')
        result_page = paginator.paginate_queryset(bookings, request)
        serializer = BookingSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)
    except Exception as e:
        return Response(
            {'error': f'Failed to retrieve booking records: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def booking_detail(request, booking_id):
    """Get booking details"""
    try:
        booking = Booking.objects.get(id=booking_id)
        serializer = BookingSerializer(booking)
        return Response(serializer.data)
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking record does not exist'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
def booking_create(request):
    """Create a booking record"""
    try:
        serializer = BookingSerializer(data=request.data)
        if serializer.is_valid():
            # Calculate total amount
            screening = serializer.validated_data['screening']
            seat_count = serializer.validated_data['seat_count']
            total_amount = screening.price * seat_count

            # Save booking record
            booking = serializer.save(total_amount=total_amount)

            # Update available seats
            screening.available_seats -= seat_count
            screening.save()

            # Also save to file backup
            file_manager = BookingFileManager()
            file_data = {
                'screening_id': screening.id,
                'customer_name': booking.customer_name,
                'customer_phone': booking.customer_phone,
                'customer_email': booking.customer_email,
                'seat_count': seat_count,
                'total_amount': float(total_amount),
                'status': booking.status
            }
            file_manager.save_booking(file_data)

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {'error': f'Failed to create booking record: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT'])
def booking_update(request, booking_id):
    """Update a booking record"""
    try:
        booking = Booking.objects.get(id=booking_id)
        serializer = BookingSerializer(booking, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking record does not exist'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['DELETE'])
def booking_delete(request, booking_id):
    """Delete a booking record"""
    try:
        booking = Booking.objects.get(id=booking_id)
        booking.delete()
        return Response(
            {'message': 'Booking record deleted successfully'},
            status=status.HTTP_204_NO_CONTENT
        )
    except Booking.DoesNotExist:
        return Response(
            {'error': 'Booking record does not exist'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def booking_search(request):
    """Search booking records"""
    try:
        customer_name = request.GET.get('customer_name', '')
        customer_phone = request.GET.get('customer_phone', '')
        status_filter = request.GET.get('status', '')

        bookings = Booking.objects.select_related('screening__movie', 'screening__cinema')

        if customer_name:
            bookings = bookings.filter(customer_name__icontains=customer_name)
        if customer_phone:
            bookings = bookings.filter(customer_phone__icontains=customer_phone)
        if status_filter:
            bookings = bookings.filter(status=status_filter)

        bookings = bookings.order_by('-booking_time')

        paginator = CustomPagination()
        result_page = paginator.paginate_queryset(bookings, request)
        serializer = BookingSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)

    except Exception as e:
        return Response(
            {'error': f'Failed to search booking records: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )