from rest_framework.decorators import api_view, authentication_classes, permission_classes, renderer_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from rest_framework.response import Response
from django.shortcuts import render, redirect,get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import xml.etree.ElementTree as ET
from .models import *
from datetime import datetime
from datetime import date, timedelta
from django.template.loader import render_to_string
import random
import string
from .serializers import AppointmentSerializer
from rest_framework.renderers import JSONRenderer


working_hours = ['9:00', '09:30', '10:00', '10:30', '11:00', '11:30', '12:00', '12:30', '13:00', '13:30', 
                 '14:00', '14:30', '15:00', '15:30', '16:00', '16:30', '17:00', '17:30', '18:00', '18:30']



def index(request):
    return render(request, 'index.html')

def services(request):
    services = Service.objects.all()
    service_types = ServiceType.objects.all()
    return render(request, 'services.html', {'services': services, 'service_types':service_types})

def actions(request):
    return render(request, 'appointment_actions.html')

def appointment_type(request):
    service_types = ServiceType.objects.all()
    return render(request, 'appointment_type.html', {'service_types':service_types})

def appointment(request, service_type):
    #today = date.today()
    today = datetime.strptime('2025-12-15', '%Y-%m-%d')
    services = Service.objects.filter(service_type = service_type)
    employees = Employee.objects.filter(service_type = service_type)
    appointments = Appointment.objects.filter(employee__in= employees, date_of_appointment = today)
    
    print(today)
    return render(request, 'appointment.html', {'services': services, 'employees': employees, 'appointments': appointments, 'hours': working_hours, 'today': today})

def process_appointment(request):
    if request.method == "POST":
        request.session['action'] =  request.POST.get('action')
        request.session['phone'] = request.POST.get('phone')
        print(request.POST.get('client_name') )
        client_name = request.POST.get('client_name')
        client_phone = request.POST.get('client_phone')
        client_email = request.POST.get('client_email')
        client, created = Client.objects.get_or_create(
            name=client_name,
            phone=client_phone,
            defaults={
                'name': client_name,
                'phone': client_phone,
                'email': client_email,
            })
        
        if Appointment.objects.filter(client=client, status=1).count() >= 3 :
            return render(request, 'forbid_appointment.html')
        

        employee = Employee.objects.get(id=request.POST.get('employee'))
        status =  AppointmentStatus.objects.get(id=1)
        date_of_appointment = request.POST.get('appointment-start-date')
        time_of_appointment = request.POST.get('appointment-start-time')
        services = request.POST.getlist('services')

        total_duration = 0
        services_str = ','.join(services)
        for s in services:
            print(s)
            total_duration += Service.objects.get(name = s).duration
            services_str
        print(time_of_appointment, timedelta(hours=total_duration))
        end_time = datetime.strptime(time_of_appointment,'%H:%M') + timedelta(hours=total_duration)
        appointment = {
            'client': client.id,
            'employee': employee.id,
            'status': status.id,
            'date_of_appointment': str(date_of_appointment),
            'time_of_appointment': str(time_of_appointment),
            'end_time': str(end_time),
            'services': services
        }
        request.session['appointment'] = appointment
    return redirect('get_code')

def new_appointment(request):
    appointment_data = request.session['appointment']
    services_str = ','.join(appointment_data['services'])
    appointment, created = Appointment.objects.get_or_create(
            client= appointment_data['client'],
            employee= appointment_data['employee'],
            date_of_appointment= appointment_data['date_of_appointment'],
            time_of_appointment= appointment_data['time_of_appointment'],
            defaults={
                'client':  Client.objects.get(id = appointment_data['client']),
                'employee':  Employee.objects.get(id = appointment_data['employee']),
                'status':  AppointmentStatus.objects.get(id = appointment_data['status']),
                'date_of_appointment':  datetime.strptime(appointment_data['date_of_appointment'],'%Y-%m-%d'),
                'time_of_appointment':  datetime.strptime(appointment_data['time_of_appointment'],'%H:%M'),
                'end_time':  datetime.strptime(appointment_data['end_time'][11:-3],'%H:%M'),
                'services':  services_str
        })
    return render(request, 'confirm_appointment.html')

def confirm_appointment(request):
    return render(request, 'confirm_appointment.html')

def forbid_appointment(request):
    return render(request, 'forbid_appointment.html')

def get_phone(request):
    if request.method == "POST":
       request.session['action'] =  request.POST.get('action')
    return render(request, 'get_phone.html')

def get_code(request):
    request.session['phone'] = request.POST.get('phone')
    characters = string.digits
    code = ''.join(random.choices(characters, k=6))
    request.session['code'] = code
    print(code)
    return render(request, 'code.html', {'code':code,})

def code_confirm(request):
    code = request.session.get('code')
    if request.method == "POST":
        print(code, request.POST.get('code'))
        if code == request.POST.get('code'):
            print(request.session['action'])
            if request.session['action'] == 'create':
                return redirect('new_appointment')
            return redirect('choose_appointment')
    return render(request, 'code.html', {'code':code, 'incorrect':True})



def choose_appointment(request):
    try:
        client = Client.objects.get(phone = request.session['phone'])
        appointments = Appointment.objects.filter(client=client, status = 1)
        if appointments.count() > 0:
            print(appointments)
            print(appointments.count())
            return render(request, 'choose_appointment.html', {'appointments':appointments})
    except: 
        print('AAAAAAAAAAAAAAAAAA')
        return render(request, 'appointment_404.html')

def cancel_or_edit_appointment(request, service_type, appointment_id):
    if request.session['action'] =='edit':
        appointment = Appointment.objects.get(id = appointment_id)
        today = datetime.strptime('2025-12-15', '%Y-%m-%d')
        current_services = appointment.services.split(',')
        services = Service.objects.filter(service_type = service_type)
        employees = Employee.objects.filter(service_type = service_type)
        appointments = Appointment.objects.filter(employee__in= employees, date_of_appointment = today)
        print(current_services)
        return render(request, 'appointment.html', {'services': services, 'employees': employees, 'appointments': appointments, 'hours': working_hours, 'today': today, 'current_appointment': appointment, 'current_services': current_services})
    elif request.session['action'] =='cancel':
        appointment = Appointment.objects.get(id = appointment_id)
        appointment.status = AppointmentStatus.objects.get(name = 'Отменена')
        appointment.in_1C = False
        appointment.save()
        return render(request, 'appointment_canceled.html')
    return render(request, 'error.html')


def appointment_canceled(request):
    return render(request, 'appointment_canceled.html')




def edited_appointment(request, appointment_id):
    if request.method == "POST":
        print(request.POST.get('client_name') )
        client_name = request.POST.get('client_name')
        client_phone = request.POST.get('client_phone')
        client_email = request.POST.get('client_email')
        client, created = Client.objects.get_or_create(
            phone=client_phone,
            defaults={
                'name': client_name,
                'phone': client_phone,
                'email': client_email,
            })
               

        employee = Employee.objects.get(id=request.POST.get('employee'))
        status =  AppointmentStatus.objects.get(id=1)
        date_of_appointment = request.POST.get('appointment-start-date')
        time_of_appointment = request.POST.get('appointment-start-time')
        services = request.POST.getlist('services')

        total_duration = 0
        services_str = ','.join(services)
        for s in services:
            print(s)
            total_duration += Service.objects.get(name = s).duration
        print(time_of_appointment, timedelta(hours=total_duration))
        end_time = datetime.strptime(time_of_appointment,'%H:%M') + timedelta(hours=total_duration)
        appointment = Appointment.objects.get(id = appointment_id)
        appointment.client = client
        appointment.employee = employee
        appointment.date_of_appointment = date_of_appointment
        appointment.time_of_appointment = time_of_appointment
        appointment.end_time = end_time
        appointment.services = services_str
        appointment.in_1C = False
        appointment.save()
    return render(request, 'confirm_appointment.html')


def get_appointments_by_date(request, service_type):
    if request.method == 'GET' and 'date' in request.GET:
        selected_date = request.GET.get('date')
        employees = Employee.objects.filter(service_type=service_type)
        
        try:
            from datetime import datetime
            date_obj = datetime.strptime(selected_date, '%Y-%m-%d').date()
            appointments = Appointment.objects.filter(
                employee__in=employees, 
                date_of_appointment=date_obj
            )
            
            html = render_to_string('calendar.html', {
                'employees': employees,
                'appointments': appointments,
                'hours': working_hours,
            })
            
            return JsonResponse({'success': True, 'html': html})
            
        except ValueError:
            return JsonResponse({'success': False, 'error': 'Invalid date format'})
    
    return JsonResponse({'success': False, 'error': 'No date provided'})
    
def change_cost_duration(request):
    service = Service.objects.get(name = request.GET.get('service'))
    data = {
        'cost':service.cost,
        'duration':service.duration,
    }
    return JsonResponse(data, safe=False)



@api_view(['GET'])
@renderer_classes([JSONRenderer])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def get_new_appointments(request):
    limit = 100

    queryset = Appointment.objects.filter(in_1C=False)
    queryset2 = Client.objects.filter(in_1C=False)

    queryset = queryset[:int(limit)]
    print(queryset)
    serializer = AppointmentSerializer(queryset, many=True)
    print('//////////////////////////////////////////////////////')
    print(serializer.data)
    return Response({
        'count': queryset.count(),
        'appointments': serializer.data,
        'clients': list(queryset2.values()),
    })


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def mark_sync(request):
    ids = request.data.get('ids', [])
    codes = request.data.get('codes', [])
    print(ids)
    print(codes)

    if len(ids) > 0:
        for i in range(len(ids)):
            updated = Client.objects.filter(
                id=ids[i],
                in_1C=False
            ).update(in_1C=True, code_1c = codes[i])
        print(updated)
        return Response({'updated': updated})
    return Response({'updated': 'Нечего обновлять'})


@api_view(['POST'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def mark_sync_app(request):
    ids = request.data.get('ids', [])
    codes = request.data.get('codes', [])
    print(ids)
    print(codes)

    if len(ids) > 0:
        for i in range(len(ids)):
            updated = Appointment.objects.filter(
                id=ids[i],
                in_1C=False
            ).update(in_1C=True, code_1c = codes[i])
        print(updated)
        return Response({'updated': updated})
    return Response({'updated': 'Нечего обновлять'})















@csrf_exempt
def get_service(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("Получено из 1С:", data)
            print(data['name'])

            object, created = Service.objects.update_or_create(
            name=data['name'],
            defaults={
                'name': data['name'],
                'service_type': ServiceType.objects.get(name= data['service_type']),
                'duration': float(data['duration'].replace(',', '.')),
                'cost': float(data['cost'].replace('\xa0', '')),
            })
            if created:
                print(f"A new object, {object.name}, was created.")
            else:
                print(f"object {object.name} was updated.")

            return JsonResponse({
                'status': 'success',
                'message': 'AAAAAAAAAAAAAAAA',
                'received_data': data
            })
        except json.JSONDecodeError:
            print("Тело запроса:", request.body.decode('utf-8'))
            return JsonResponse({
                'status': 'error',
                'message': 'Невалидный JSON'
            }, status=400)
    
    return JsonResponse({'message': 'Используйте POST запрос'})

@csrf_exempt
def get_employee(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("Получено из 1С:", data)
            print(data['name'])

            object, created = Employee.objects.update_or_create(
            name=data['name'],
            defaults={
                'name': data['name'],
                'service_type': ServiceType.objects.get(name= data['service_type']),
                'title': data['title'],
                'code_1c': data['code_1c'],
            })
            if created:
                print(f"A new object, {object.name}, was created.")
            else:
                print(f"object {object.name} was updated.")

            return JsonResponse({
                'status': 'success',
                'message': 'AAAAAAAAAAAAAAAA',
                'received_data': data
            })
        except json.JSONDecodeError:
            print("Тело запроса:", request.body.decode('utf-8'))
            return JsonResponse({
                'status': 'error',
                'message': 'Невалидный JSON'
            }, status=400)
    
    return JsonResponse({'message': 'Используйте POST запрос'})

@csrf_exempt
def get_client(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("Получено из 1С:", data)
            print(data['name'])

            object, created = Client.objects.update_or_create(
            phone=data['phone'],
            defaults={
                'name': data['name'],
                'phone': data['phone'],
                'email': data['email'],
                'in_1C': True,
                'code_1c': data['code_1c'],
            })
            if created:
                print(f"A new object, {object.name}, was created.")
            else:
                print(f"object {object.name} was updated.")

            return JsonResponse({
                'status': 'success',
                'message': 'AAAAAAAAAAAAAAAA',
                'received_data': data
            })
        except json.JSONDecodeError:
            print("Тело запроса:", request.body.decode('utf-8'))
            return JsonResponse({
                'status': 'error',
                'message': 'Невалидный JSON'
            }, status=400)
    
    return JsonResponse({'message': 'Используйте POST запрос'})

@csrf_exempt
def get_appointment(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("Получено из 1С:", data)

            if Appointment.objects.filter(code_1c = data['code_1c']).count() == 0:
                object, created = Appointment.objects.update_or_create(
                client = Client.objects.get(name = data['client']),
                employee = Employee.objects.get(name = data['employee']),
                date_of_appointment = datetime.strptime(data['date_of_appointment'],'%d.%m.%Y'),
                time_of_appointment = datetime.strptime(data['time_of_appointment'],'%H:%M:%S'),
                defaults={
                    'client': Client.objects.get(name= data['client']),
                    'employee': Employee.objects.get(name= data['employee']),
                    'status': AppointmentStatus.objects.get(name= data['status']),
                    'date_of_appointment': datetime.strptime(data['date_of_appointment'],'%d.%m.%Y'),
                    'time_of_appointment': datetime.strptime(data['time_of_appointment'],'%H:%M:%S'),
                    'end_time': datetime.strptime(data['end_time'],'%H:%M:%S'),
                    'in_1C': True,
                    'code_1c': data['code_1c'],
                })
            else:
                object, created = Appointment.objects.update_or_create(
                code_1c = data['code_1c'],
                defaults={
                    'client': Client.objects.get(name= data['client']),
                    'employee': Employee.objects.get(name= data['employee']),
                    'status': AppointmentStatus.objects.get(name= data['status']),
                    'date_of_appointment': datetime.strptime(data['date_of_appointment'],'%d.%m.%Y'),
                    'time_of_appointment': datetime.strptime(data['time_of_appointment'],'%H:%M:%S'),
                    'end_time': datetime.strptime(data['end_time'],'%H:%M:%S'),
                    'in_1C': True,
                    'code_1c': data['code_1c'],
                })
                
            if created:
                print(f"A new object, {object}, was created.")
            else:
                print(f"object {object} was updated.")


            return JsonResponse({
                'status': 'success',
                'message': 'AAAAAAAAAAAAAAAA',
                'received_data': data
            })
        except json.JSONDecodeError:
            print("Тело запроса:", request.body.decode('utf-8'))
            return JsonResponse({
                'status': 'error',
                'message': 'Невалидный JSON'
            }, status=400)
    
    return JsonResponse({'message': 'Используйте POST запрос'})

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def test(request):
    if request.method == 'POST':
        print('AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA')
        try:
            data = json.loads(request.body)
            print("Получено из 1С:", data)
            return JsonResponse({
                'status': 'success',
                'message': 'AAAAAAAAAAAAAAAA',
                'received_data': data
            })
        except json.JSONDecodeError:
            print("Тело запроса:", request.body.decode('utf-8'))
            return JsonResponse({
                'status': 'error',
                'message': 'Невалидный JSON'
            }, status=400)
    
    return JsonResponse({'message': 'Используйте POST запрос'})


    