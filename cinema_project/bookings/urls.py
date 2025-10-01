from django.urls import path
from . import views

urlpatterns = [
    # 电影相关
    path('movies/', views.movie_list, name='movie-list'),
    path('movies/<int:movie_id>/', views.movie_detail, name='movie-detail'),

    # 影院相关
    path('cinemas/', views.cinema_list, name='cinema-list'),

    # 场次相关
    path('screenings/', views.screening_list, name='screening-list'),
    path('screenings/<int:screening_id>/', views.screening_detail, name='screening-detail'),
    path('screenings/search/', views.screening_search, name='screening-search'),

    # 订票相关
    path('bookings/', views.booking_list, name='booking-list'),
    path('bookings/create/', views.booking_create, name='booking-create'),
    path('bookings/<int:booking_id>/', views.booking_detail, name='booking-detail'),
    path('bookings/<int:booking_id>/update/', views.booking_update, name='booking-update'),
    path('bookings/<int:booking_id>/delete/', views.booking_delete, name='booking-delete'),
    path('bookings/search/', views.booking_search, name='booking-search'),
]