from django.urls import path
from . import views
urlpatterns = [
    path('reserve/', views.create_reservation, name='create_reservation'),
    path('reserve/<int:pk>/accept/', views.accept_reservation, name='accept_resservation'),
    path('reservations/', views.list_reservation, name='list_reservation'),
    path('schedules/available/<str:date_str>/', views.get_available_schedules)
]
