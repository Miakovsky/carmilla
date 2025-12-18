from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User

class ServiceType(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name = 'Наименование')

    class Meta:
        verbose_name = 'Вид услуг'
        verbose_name_plural = 'Виды услуг'

    def __str__(self):
        return self.name
    
class Service(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name = 'Наименование')
    service_type = models.ForeignKey(ServiceType, on_delete=models.CASCADE, verbose_name = 'Вид услуг', blank=True, null = True)
    cost = models.FloatField(verbose_name = 'Стоимость')
    duration = models.FloatField(verbose_name = 'Длительность')

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'

    def __str__(self):
        return self.name
    
class Employee(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name = 'ФИО')
    title = models.CharField(max_length=200, verbose_name = 'Должность')
    service_type = models.ForeignKey(ServiceType, on_delete=models.CASCADE, verbose_name = 'Вид услуг', blank=True, null = True)
    code_1c = models.CharField(max_length=10, verbose_name = 'Код', blank=True, null = True)
    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        return self.name+" "+self.title
    
class Client(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name = 'Имя')
    phone = models.CharField(max_length=200, verbose_name = 'Номер телефона')
    email = models.CharField(max_length=200,verbose_name = 'Электроная почта', blank=True, null = True)
    in_1C = models.BooleanField(default=False, verbose_name = 'В 1С')
    code_1c = models.CharField(max_length=10, verbose_name = 'Код', blank=True, null = True)

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'

    def __str__(self):
        return self.name
    
class AppointmentStatus(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name = 'Наименование')

    class Meta:
        verbose_name = 'Статус записи'
        verbose_name_plural = 'Статусы записей'

    def __str__(self):
        return self.name
    
class Appointment(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, verbose_name = 'Клиент')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name = 'Сотрудник')
    status =  models.ForeignKey(AppointmentStatus, on_delete=models.CASCADE, verbose_name = 'Статус записи')
    date_of_appointment = models.DateField(verbose_name = 'Дата записи')
    time_of_appointment = models.TimeField(verbose_name = 'Время записи')
    end_time = models.TimeField(verbose_name = 'Время окончания записи', blank=True, null = True)
    services = models.CharField(max_length=500, verbose_name = 'Услуги', blank=True, null = True)
    in_1C = models.BooleanField(default=False, verbose_name = 'В 1С')
    code_1c = models.CharField(max_length=10, verbose_name = 'Код', blank=True, null = True)

    class Meta:
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'

    def __str__(self):
        return f'{self.employee}({self.date_of_appointment} {self.time_of_appointment})'