from django.contrib import admin
from .models import Patient, Appointment, MedicalRecord


class AppointmentInline(admin.TabularInline):
    model = Appointment
    extra = 1 

class MedicalRecordInline(admin.StackedInline):
    model = MedicalRecord
    extra = 0

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('id', 'first_name', 'last_name', 'email', 'phone_number')
    search_fields = ('first_name', 'last_name', 'email', 'phone_number') 
    inlines = [AppointmentInline, MedicalRecordInline]
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'patient', 'appointment_date', 'appointment_time', 'shift')
    
    list_filter = ('appointment_date', 'shift')
    
    search_fields = ('full_name', 'patient__first_name', 'patient__email')
    
    list_editable = ('shift',)

@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    list_display = ('patient', 'created_at')
    readonly_fields = ('created_at',)