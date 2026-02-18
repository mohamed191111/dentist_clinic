from django.urls import path
from . import views
from .views import ai_chat_view

urlpatterns = [
    path('home/', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('', views.login_view, name='login'),
    path('appointment/', views.appointment_view, name='appointment'),
    path('ai-chat/', ai_chat_view, name='ai_chat'),
    path('dashbord/', views.dashbord_view, name='dashbord'),
    path('dashbord/delete/<int:pk>/', views.delete_appointment, name='delete_appointment'),
    
    # مسار الدكتور (بيحتاج ID المريض)
    path('medical-record/<int:patient_id>/', views.patient_medical_record_view, name='medical_record'), 
    
    # مسار المريض (مش بيحتاج ID لأنه بيفتح سجله الشخصي)
    path('my-medical-record/', views.patient_medical_record_view, name='medical_record_self'),
]



