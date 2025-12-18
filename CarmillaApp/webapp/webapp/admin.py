from django.contrib import admin
from .models import *
from django.core.mail import send_mail
import string
from datetime import date

admin.site.site_header = 'Кармилла'
admin.site.site_title = 'Кармилла'

class ServiceTypeAdmin(admin.ModelAdmin):
    list_display = ['name']

class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'cost', 'duration']


class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['name', 'title']
    list_filter = ['title']

class ClientAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'email']

class AppointmentStatusAdmin(admin.ModelAdmin):
    list_display = ['name']

class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['id','client', 'employee', 'status','date_of_appointment', 'time_of_appointment']

admin.site.register(ServiceType, ServiceTypeAdmin)
admin.site.register(Service, ServiceAdmin)
admin.site.register(Employee, EmployeeAdmin)
admin.site.register(Client, ClientAdmin)
admin.site.register(AppointmentStatus, AppointmentStatusAdmin)
admin.site.register(Appointment, AppointmentAdmin)