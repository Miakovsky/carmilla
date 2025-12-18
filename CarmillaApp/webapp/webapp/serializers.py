from rest_framework import serializers
from datetime import datetime
from .models import *

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ('id', 'name', 'phone')

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ('id', 'name', 'code_1c')

class StatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = AppointmentStatus
        fields = ('id', 'name')

class AppointmentSerializer(serializers.ModelSerializer):
    client = ClientSerializer()
    employee = EmployeeSerializer()
    status = StatusSerializer()
    class Meta:
        model = Appointment
        fields = '__all__'

