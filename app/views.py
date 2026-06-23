from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction
from django.db.models import Count
from .models import *


@api_view(['POST'])
def create_reservation(request):
    data = request.data
    date = data.get('date')
    schedule_id = data.get('schedule_id')
    name = data.get('client_name')
    phone= data.get('client_phone')
    
    if not all([data, schedule_id, name, phone]):
        return Response({'wrong': 'There arent available barbers on the system'})
    try:
        with transaction.atomic():
            total_barbers = Barber.objects.filter(active=True).count()
            if total_barbers == 0:
                return Response({'wrong': 'There arent available barbers on the system'})
            busy_reservations = Reservation.objects.filter(
                date=date,
                schedule_id = schedule_id,
                state__in=['PENDING', 'ACEPTED']
                
            ).count()
            
            if busy_reservations >= total_barbers:
                return Response({'wrong': 'Sorry, this turn has just ended'})
            
            free_barber = Barber.objects.filter(active=True).exclude(
                reservation__date=date,
                reservation__schedule_id=schedule_id,
                reservation__state__in=['PENDING', 'ACEPTED']
            ).first()
            if not free_barber:
                return Response({'wrong': 'Error assigning barber, please try again'})
            
            
            new_reservation = Reservation.objects.create(
                client_name = name,
                client_phone = phone,
                date = date,
                schedule_id = schedule_id,
                barber= free_barber,
                state= 'PENDING'
            )
            
            return Response({
                'menssage' : 'Reservation created succesfully',
                'id_reservation': new_reservation.id,
                'barber_assigned': free_barber.name
            }, status = 201)
            
    except Exception as e:
        return Response({'wrong': 'problem with the reservation'})
    
    
@api_view(['PATCH'])
def accept_reservation(request, pk):
    try:
        reservation = Reservation.objects.get(id=pk)
    except Reservation.DoesNotExist:
        return Response({'wrong': 'The reservation doesnt exists'})
    new_status = request.data.get('state', 'ACEPTED')
    reservation.state = new_status
    reservation.save()
    
    return Response({
        'message' : 'Reservations state updated succesfully',
        'id_reservation': reservation.id,
        'client': reservation.client_name,
        'new_status': reservation.state
    },status=200)

@api_view(['GET'])
def list_reservation(request):
    reservations = Reservation.objects.values(
        'id',
        'client_name',
        'client_phone',
        'date',
        'schedule_id',
        'barber__name',
        'state'
    ).order_by('-date', '-schedule_id')
    
    return Response(list(reservations), status=200)


