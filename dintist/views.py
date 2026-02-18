from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
import json
import google.generativeai as genai
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt 
from .models import Patient, Appointment, MedicalRecord
from django.db.models import Count
from django.db import IntegrityError
from django.shortcuts import render, redirect, get_object_or_404
from datetime import date
from django.shortcuts import render, get_object_or_404, redirect



@login_required
def dashbord_view(request):
    if not request.user.is_staff:
        return redirect('home')

    today = date.today()
    
    today_appointments = Appointment.objects.filter(appointment_date=today).order_by('appointment_time')
    
    other_appointments = Appointment.objects.exclude(appointment_date=today).order_by('appointment_date', 'appointment_time')
    
    total_count = Appointment.objects.count()
    today_count = today_appointments.count()

    context = {
        'today_appointments': today_appointments,
        'other_appointments': other_appointments,
        'total_count': total_count,
        'today_count': today_count,
    }
    return render(request, 'pages/dashbord.html', context)

# كود حذف الموعد
@login_required
def delete_appointment(request, pk):
    if request.user.is_staff:
        appointment = get_object_or_404(Appointment, pk=pk)
        appointment.delete()
    return redirect('dashbord')



@csrf_exempt
def ai_chat_view(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')

            chat_history = request.session.get('chat_history', [])
            model = genai.GenerativeModel('models/gemini-3-flash-preview')
            
            formatted_history = []
            
            system_instruction = "أنت مساعد طبي ذكي في عيادة أسنان."
            
            for msg in chat_history:
                formatted_history.append({
                    "role": msg['role'],
                    "parts": [msg['content']]
                })

     
     
            chat = model.start_chat(history=formatted_history)
            
            
            response = chat.send_message(user_message)
            
            
            chat_history.append({"role": "user", "content": user_message})
            chat_history.append({"role": "model", "content": response.text})

            
            if len(chat_history) > 10:
                chat_history = chat_history[-10:]

            
            request.session['chat_history'] = chat_history
            request.session.modified = True
            
            return JsonResponse({'reply': response.text})

        except Exception as e:
            print(f"Error: {str(e)}")
            return JsonResponse({'reply': 'عذراً، الموديل الجديد بيتدلع شوية، جرب تاني!'}, status=200)

@login_required 
def appointment_view(request):
    if request.method == 'POST':
        f_name = request.POST.get('first_name')
        l_name = request.POST.get('last_name')
        age = request.POST.get('age')
        date = request.POST.get('date')
        time = request.POST.get('time') 
        shift = request.POST.get('shift')
        gender = request.POST.get('gender')
        
        full_name = f"{f_name} {l_name}"


        if Appointment.objects.filter(appointment_date=date, appointment_time=time).exists():
            messages.error(request, 'عذراً، هذا الموعد محجوز بالفعل. يرجى اختيار وقت أو تاريخ آخر.')
            return render(request, 'pages/home.html', {'scroll_to_appointment': True}) 

        try:
           
            new_appointment = Appointment.objects.create(
                patient=request.user,
                full_name=full_name,
                gender=gender,
                age=age,
                appointment_date=date,
                appointment_time=time, 
                shift=shift
            )
            
            messages.success(request, 'تم حجز الموعد بنجاح!')
            return redirect('home') 

        except IntegrityError:
            messages.error(request, 'هذا الموعد تم حجزه للتو، يرجى اختيار وقت آخر.')
            return redirect('home')
        except Exception as e:
            # print(f"Error saving appointment: {e}")
            messages.error(request, 'حدث خطأ غير متوقع، يرجى المحاولة لاحقاً.')
            return redirect('home')

    return render(request, 'pages/home.html')



def login_view(request):
    if request.method == 'POST':

        email = request.POST.get('email')
        password = request.POST.get('password')

        
        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"مرحباً بك مجدداً {user.first_name}")
            return redirect('home')  
        else:
            messages.error(request, "خطأ في البريد الإلكتروني أو كلمة المرور")
            print("Login failed for email:", email) 

    return render(request, 'pages/login.html') 

def home_view(request):
    return render(request, 'pages/home.html')


@login_required
def patient_medical_record_view(request, patient_id=None):
    # 1. تحديد المريض: هل هو من الـ ID (دكتور) ولا المستخدم الحالي (مريض)؟
    if patient_id:
        # لو فيه ID يبقى الطبيب هو اللي داخل
        patient = get_object_or_404(Patient, id=patient_id)
    else:
        # لو مفيش ID يبقى المريض داخل يشوف سجله هو
        # بنفترض هنا إن موديل المريض مرتبط بالـ User أو هو نفسه الـ User
        try:
            # لو المريض مسجل كـ Patient مرتبط بالـ User
            patient = Patient.objects.get(id=request.user.id)
        except Patient.DoesNotExist:
            messages.error(request, "لم يتم العثور على بيانات مريض لهذا الحساب.")
            return redirect('home')

    # 2. جلب كل السجلات الطبية
    records = patient.medical_records.all().order_by('-created_at')

    # 3. التعامل مع الإضافة (للطبيب فقط)
    if request.method == 'POST':
        # تأمين: المريض نفسه ميقدرش يضيف سجل لنفسه، الطبيب بس (is_staff)
        if not request.user.is_staff:
            messages.error(request, "عفواً، لا تملك صلاحية إضافة سجلات طبية.")
            return redirect('medical_record_self')

        history_data = request.POST.get('history')
        diagnosis_data = request.POST.get('diagnosis')

        if history_data and diagnosis_data:
            MedicalRecord.objects.create(
                patient=patient,
                history=history_data,
                diagnosis=diagnosis_data
            )
            messages.success(request, 'تم حفظ السجل الطبي بنجاح!')
            # نرجع لصفحة المريض بالـ ID بتاعه
            return redirect('medical_record', patient_id=patient.id)

    context = {
        'patient': patient,
        'records': records,
    }
    return render(request, 'pages/medical_record.html', context)

def register_view(request):
    if request.method == 'POST':

        
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')

        try:

            if Patient.objects.filter(email=email).exists():
                messages.error(request, 'هذا البريد الإلكتروني مسجل بالفعل!')
                return render(request, 'pages/register.html') 

            user = Patient.objects.create_user(
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
                phone_number=phone
            )
            
            messages.success(request, 'تم إنشاء الحساب بنجاح!')
            return redirect('login') 

        except Exception as e:
            messages.error(request, f'حدث خطأ أثناء التسجيل: {e}')
            
    return render(request, 'pages/register.html')