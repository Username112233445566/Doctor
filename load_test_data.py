import os
import django
from datetime import date, time, timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User
from appointments.models import UserProfile, Specialization, Doctor, TimeSlot, Appointment

def create_test_data():
    print("Создание тестовых данных...")
    
    specializations = [
        'Терапевт',
        'Хирург', 
        'Кардиолог',
        'Невролог',
        'Офтальмолог',
        'Стоматолог',
        'Дерматолог'
    ]
    
    for spec_name in specializations:
        Specialization.objects.get_or_create(name=spec_name)
        print(f'Создана специализация: {spec_name}')
    
    doctors_data = [
        {
            'username': 'doctor_ivanov',
            'password': 'doctor123',
            'first_name': 'Иван',
            'last_name': 'Петров',
            'email': 'doctor1@example.com',
            'phone': '+79991234567',
            'specialization': 'Терапевт',
            'experience': 10,
            'bio': 'Опытный терапевт с 10-летним стажем. Специализация: общая терапия, профилактика заболеваний.'
        },
        {
            'username': 'doctor_sidorova',
            'password': 'doctor123', 
            'first_name': 'Мария',
            'last_name': 'Сидорова',
            'email': 'doctor2@example.com',
            'phone': '+79991234568',
            'specialization': 'Кардиолог',
            'experience': 8,
            'bio': 'Кардиолог высшей категории. Специализация: заболевания сердечно-сосудистой системы.'
        },
        {
            'username': 'doctor_kuznetsov',
            'password': 'doctor123',
            'first_name': 'Алексей', 
            'last_name': 'Кузнецов',
            'email': 'doctor3@example.com',
            'phone': '+79991234569',
            'specialization': 'Хирург',
            'experience': 12,
            'bio': 'Хирург с большим опытом работы. Проводит плановые и экстренные операции.'
        }
    ]
    
    for doctor_data in doctors_data:
        user, created = User.objects.get_or_create(
            username=doctor_data['username'],
            defaults={
                'first_name': doctor_data['first_name'],
                'last_name': doctor_data['last_name'],
                'email': doctor_data['email']
            }
        )
        
        if created:
            user.set_password(doctor_data['password'])
            user.save()
            
            profile, _ = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'user_type': 'doctor',
                    'phone': doctor_data['phone']
                }
            )
            
            specialization = Specialization.objects.get(name=doctor_data['specialization'])
            Doctor.objects.get_or_create(
                user_profile=profile,
                defaults={
                    'specialization': specialization,
                    'experience': doctor_data['experience'],
                    'bio': doctor_data['bio']
                }
            )
            print(f'Создан врач: {doctor_data["username"]} / {doctor_data["password"]}')
    
    patients_data = [
        {
            'username': 'patient1',
            'password': 'patient123',
            'first_name': 'Анна',
            'last_name': 'Иванова',
            'email': 'patient1@example.com',
            'phone': '+79997654321'
        },
        {
            'username': 'patient2', 
            'password': 'patient123',
            'first_name': 'Сергей',
            'last_name': 'Петров',
            'email': 'patient2@example.com',
            'phone': '+79997654322'
        },
        {
            'username': 'patient3',
            'password': 'patient123',
            'first_name': 'Ольга',
            'last_name': 'Сидорова', 
            'email': 'patient3@example.com',
            'phone': '+79997654323'
        }
    ]
    
    for patient_data in patients_data:
        user, created = User.objects.get_or_create(
            username=patient_data['username'],
            defaults={
                'first_name': patient_data['first_name'],
                'last_name': patient_data['last_name'],
                'email': patient_data['email']
            }
        )
        
        if created:
            user.set_password(patient_data['password'])
            user.save()
            
            UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'user_type': 'patient',
                    'phone': patient_data['phone']
                }
            )
            print(f'Создан пациент: {patient_data["username"]} / {patient_data["password"]}')
    
    doctors = Doctor.objects.all()
    start_date = date.today() + timedelta(days=1)
    
    for doctor in doctors:
        for day_offset in range(7):
            slot_date = start_date + timedelta(days=day_offset)
            
            for hour in range(9, 13):
                TimeSlot.objects.get_or_create(
                    doctor=doctor,
                    date=slot_date,
                    start_time=time(hour, 0),
                    end_time=time(hour, 30),
                    defaults={'is_available': True}
                )
                TimeSlot.objects.get_or_create(
                    doctor=doctor,
                    date=slot_date, 
                    start_time=time(hour, 30),
                    end_time=time(hour + 1, 0),
                    defaults={'is_available': True}
                )
            
            for hour in range(14, 18):
                TimeSlot.objects.get_or_create(
                    doctor=doctor,
                    date=slot_date,
                    start_time=time(hour, 0),
                    end_time=time(hour, 30),
                    defaults={'is_available': True}
                )
                TimeSlot.objects.get_or_create(
                    doctor=doctor,
                    date=slot_date,
                    start_time=time(hour, 30),
                    end_time=time(hour + 1, 0),
                    defaults={'is_available': True}
                )
    
    print("Созданы временные слоты для врачей")
    
    patient1 = UserProfile.objects.get(user__username='patient1')
    doctor1 = Doctor.objects.get(user_profile__user__username='doctor_ivanov')
    
    available_slot = TimeSlot.objects.filter(doctor=doctor1, is_available=True).first()
    
    if available_slot:
        available_slot.is_available = False
        available_slot.save()
        
        Appointment.objects.create(
            patient=patient1,
            time_slot=available_slot,
            doctor=doctor1,
            status='confirmed',
            symptoms='Головная боль, температура'
        )
        print("Создана тестовая запись на прием")
    
    print("\n" + "="*50)
    print("ТЕСТОВЫЕ ДАННЫЕ УСПЕШНО СОЗДАНЫ!")
    print("="*50)
    print("\nДоступные учетные записи:")
    print("Врачи:")
    for doctor in doctors_data:
        print(f"  Логин: {doctor['username']} | Пароль: {doctor['password']}")
    print("\nПациенты:")
    for patient in patients_data:
        print(f"  Логин: {patient['username']} | Пароль: {patient['password']}")
    print("\nСуперпользователь (создайте через: python manage.py createsuperuser)")

if __name__ == '__main__':
    create_test_data()