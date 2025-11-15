from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import date, time, timedelta
from .forms import UserRegisterForm, UserUpdateForm, ProfileUpdateForm
from .models import Doctor, Appointment, UserProfile, Specialization, TimeSlot

def home(request):
    return render(request, 'home.html')

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            user_profile = UserProfile.objects.create(
                user=user,
                user_type=form.cleaned_data.get('user_type'),
                phone=form.cleaned_data.get('phone')
            )
            
            if form.cleaned_data.get('user_type') == 'doctor':
                specialization = form.cleaned_data.get('specialization')
                if not specialization:
                    specialization = Specialization.objects.first()
                Doctor.objects.create(
                    user_profile=user_profile,
                    specialization=specialization,
                    experience=form.cleaned_data.get('experience') or 0,
                    bio=form.cleaned_data.get('bio') or ''
                )
            
            login(request, user)
            messages.success(request, f'Аккаунт создан для {user.username}!')
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'appointments/register.html', {'form': form})

@login_required
def profile(request):
    UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, instance=request.user.userprofile)
        
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Ваш профиль был обновлен!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.userprofile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'appointments/profile.html', context)

@login_required
def doctor_list(request):
    doctors = Doctor.objects.all()
    specializations = Specialization.objects.all()
    
    specialization_id = request.GET.get('specialization')
    if specialization_id:
        doctors = doctors.filter(specialization_id=specialization_id)
    
    search_query = request.GET.get('search')
    if search_query:
        doctors = doctors.filter(
            user_profile__user__first_name__icontains=search_query
        ) | doctors.filter(
            user_profile__user__last_name__icontains=search_query
        )
    
    return render(request, 'appointments/doctor_list.html', {
        'doctors': doctors,
        'specializations': specializations
    })

@login_required
def doctor_detail(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    
    start_date = date.today()
    end_date = start_date + timedelta(days=7)
    
    available_slots = TimeSlot.objects.filter(
        doctor=doctor,
        date__range=[start_date, end_date],
        is_available=True
    ).order_by('date', 'start_time')
    
    slots_by_date = {}
    for slot in available_slots:
        if slot.date not in slots_by_date:
            slots_by_date[slot.date] = []
        slots_by_date[slot.date].append(slot)
    
    return render(request, 'appointments/doctor_detail.html', {
        'doctor': doctor,
        'slots_by_date': slots_by_date
    })

@login_required
def book_appointment(request, slot_id):
    slot = get_object_or_404(TimeSlot, id=slot_id, is_available=True)
    user_profile = request.user.userprofile
    
    if user_profile.user_type != 'patient':
        messages.error(request, 'Только пациенты могут записываться на прием.')
        return redirect('home')
    
    if request.method == 'POST':
        symptoms = request.POST.get('symptoms', '')
        
        appointment = Appointment.objects.create(
            patient=user_profile,
            time_slot=slot,
            doctor=slot.doctor,
            symptoms=symptoms,
            status='pending'
        )
        
        slot.is_available = False
        slot.save()
        
        messages.success(request, 'Вы успешно записались на прием! Ожидайте подтверждения от врача.')
        return redirect('appointments:my_appointments')
    
    return render(request, 'appointments/book_appointment.html', {
        'slot': slot
    })

@login_required
def my_appointments(request):
    try:
        user_profile = request.user.userprofile
        if user_profile.user_type == 'patient':
            appointments = Appointment.objects.filter(patient=user_profile).order_by('-created_at')
        elif user_profile.user_type == 'doctor':
            appointments = Appointment.objects.filter(doctor=user_profile.doctor).order_by('-created_at')
        else:
            appointments = Appointment.objects.none()
    except:
        appointments = Appointment.objects.none()
    
    return render(request, 'appointments/my_appointments.html', {'appointments': appointments})

@login_required
def update_appointment_status(request, appointment_id):
    if request.method == 'POST':
        appointment = get_object_or_404(Appointment, id=appointment_id)
        new_status = request.POST.get('status')
        
        if (request.user.userprofile.user_type == 'doctor' and 
            appointment.doctor == request.user.userprofile.doctor):
            
            if new_status in ['confirmed', 'cancelled', 'completed']:
                appointment.status = new_status
                appointment.save()
                messages.success(request, f'Статус записи изменен на "{appointment.get_status_display()}"')
            else:
                messages.error(request, 'Неверный статус')
        else:
            messages.error(request, 'У вас нет прав для изменения статуса этой записи')
    
    return redirect('appointments:my_appointments')

@login_required
def manage_schedule(request):
    if request.user.userprofile.user_type != 'doctor':
        messages.error(request, 'Только врачи могут управлять расписанием.')
        return redirect('home')
    
    doctor = request.user.userprofile.doctor
    
    if request.method == 'POST':
        slot_date = request.POST.get('date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        
        if slot_date and start_time and end_time:
            TimeSlot.objects.create(
                doctor=doctor,
                date=slot_date,
                start_time=start_time,
                end_time=end_time,
                is_available=True
            )
            messages.success(request, 'Временной слот успешно добавлен!')
        
        slot_id = request.POST.get('delete_slot')
        if slot_id:
            slot = get_object_or_404(TimeSlot, id=slot_id, doctor=doctor)
            if not Appointment.objects.filter(time_slot=slot).exists():
                slot.delete()
                messages.success(request, 'Слот удален!')
            else:
                messages.error(request, 'Нельзя удалить слот с активными записями')
    
    start_date = date.today()
    end_date = start_date + timedelta(days=14)
    time_slots = TimeSlot.objects.filter(
        doctor=doctor,
        date__range=[start_date, end_date]
    ).order_by('date', 'start_time')
    
    return render(request, 'appointments/manage_schedule.html', {
        'time_slots': time_slots
    })

def custom_logout(request):
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    return redirect('home')