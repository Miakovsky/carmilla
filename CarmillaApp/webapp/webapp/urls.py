"""
URL configuration for webapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from .views import *

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('services/', services, name='services'),
    path('actions/', actions, name='actions'),
    path('appointment/', appointment_type, name='appointment_type'),
    path('appointment/<int:service_type>', appointment, name='appointment'),
    path('confirm_appointment/', confirm_appointment, name='confirm_appointment'),
    path('forbid_appointment/', forbid_appointment, name='forbid_appointment'),
    path('get_phone/', get_phone, name='get_phone'),
    path('get_code/', get_code, name='get_code'),
    path('code_confirm/', code_confirm, name='code_confirm'),
    path('choose_appointment/', choose_appointment, name='choose_appointment'),
    path('cancel_or_edit_appointment/<str:service_type>/<int:appointment_id>', cancel_or_edit_appointment, name='cancel_or_edit_appointment'),
    path('edited_appointment/<int:appointment_id>', edited_appointment, name='edited_appointment'),
    path('appointment_canceled/', appointment_canceled, name='appointment_canceled'),
    path('api/get_service', get_service),
    path('api/get_employee', get_employee),
    path('api/get_client', get_client),
    path('api/get_appointment', get_appointment),
    path('api/get_new_appointments', get_new_appointments),
    path('api/mark_sync', mark_sync),
    path('api/mark_sync_app', mark_sync_app),
    path('api/test', test),
    path('appointment-by-date/<str:service_type>/', get_appointments_by_date, name='appointments_by_date'),
    path('new_appointment', new_appointment, name='new_appointment'),
    path('process_appointment', process_appointment, name='process_appointment'),
    path('change_cost_duration/', change_cost_duration, name='change_cost_duration'),
]
