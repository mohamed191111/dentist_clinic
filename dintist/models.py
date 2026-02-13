from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.exceptions import ValidationError

class PatientManager(BaseUserManager):
    def create_user(self, email, first_name, last_name, password=None, **extra_fields):
        if not email:
            raise ValueError('يجب أن يكون للمستخدم بريد إلكتروني')
        email = self.normalize_email(email)
        user = self.model(email=email, first_name=first_name, last_name=last_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, first_name, last_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, first_name, last_name, password, **extra_fields)

class Patient(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=50)
    
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = PatientManager()

    USERNAME_FIELD = 'email' 
    REQUIRED_FIELDS = ['first_name', 'last_name'] 

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Appointment(models.Model):
    SHIFT_CHOICES = [
        ('morning', 'Morning'),
        ('evening', 'Evening'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    full_name = models.CharField(max_length=255)
    gender = models.CharField(max_length=20)
    age = models.IntegerField()
    appointment_date = models.DateField() 
    appointment_time = models.TimeField()
    shift = models.CharField(max_length=20, choices=SHIFT_CHOICES)

    class Meta:

        constraints = [
            models.UniqueConstraint(
                fields=['appointment_date', 'appointment_time'], 
                name='unique_appointment_slot'
            )
        ]

    def clean(self):

        if Appointment.objects.filter(appointment_date=self.appointment_date, appointment_time=self.appointment_time).exists():
            raise ValidationError('عذراً، هذا الموعد (التاريخ والوقت) محجوز بالفعل لشخص آخر.')

    def __str__(self):
        return f"Appointment for {self.full_name} on {self.appointment_date} at {self.appointment_time}"

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_records')
    history = models.TextField()
    diagnosis = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Record for {self.patient} - {self.created_at.date()}"