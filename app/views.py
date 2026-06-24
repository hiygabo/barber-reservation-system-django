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
    receipt = request.FILES.get('receipt_image')
    
    if not all([date, schedule_id, name, phone]):
        return Response({'wrong': 'There arent available barbers on the system'}, status=400)
    try:
        with transaction.atomic():
            total_barbers = Barber.objects.filter(active=True).count()
            if total_barbers == 0:
                return Response({'wrong': 'There arent available barbers on the system'}, status=400)
            busy_reservations = Reservation.objects.filter(
                date=date,
                schedule_id = schedule_id,
                state__in=['PENDING', 'ACEPTED']
                
            ).count()
            
            if busy_reservations >= total_barbers:
                return Response({'wrong': 'Sorry, this turn has just ended'}, status=400)
            
            free_barber = Barber.objects.filter(active=True).exclude(
                reservation__date=date,
                reservation__schedule_id=schedule_id,
                reservation__state__in=['PENDING', 'ACEPTED']
            ).first()
            if not free_barber:
                return Response({'wrong': 'Error assigning barber, please try again'}, status=409)
            
            
            new_reservation = Reservation.objects.create(
                client_name = name,
                client_phone = phone,
                date = date,
                schedule_id = schedule_id,
                barber= free_barber,
                state= 'PENDING',
                receipt_image = receipt
            )
            
            return Response({
                'menssage' : 'Reservation created succesfully',
                'id_reservation': new_reservation.id,
                'barber_assigned': free_barber.name
            }, status = 201)
            
    except Exception as e:
        print('Error on bd')
        return Response({'wrong': f'problem with the reservation: {str(e)}'}, status=500)
    
    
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
        'schedule__hour',
        'barber__name',
        'state',
        'receipt_image'
    ).order_by('-date', '-schedule__hour')
    
    return Response(list(reservations), status=200)

@api_view(['GET'])
def get_available_schedules(request, date_str):
    total_barbers = Barber.objects.filter(active=True).count()
    if total_barbers == 0:
        return Response([])
    
    all_schedules = Schedule.objects.all().order_by('hour')
    available_schedules = []
    
    for schedule in all_schedules:
        busy = Reservation.objects.filter(
            date=date_str,
            schedule_id = schedule.id,
            state__in=['PENDIENTE', 'ACEPTADA']
        ).count()
        
        if busy < total_barbers:
            available_schedules.append({
                'id': schedule.id,
                'hour': schedule.hour.strftime("%H:%M")
            })
            
    return Response(available_schedules, status=200)