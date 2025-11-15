from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile, Specialization

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    phone = forms.CharField(max_length=15, required=True)
    user_type = forms.ChoiceField(choices=UserProfile.USER_TYPES, required=True)
    
    specialization = forms.ModelChoiceField(
        queryset=Specialization.objects.all(),
        required=False,
        label='Специализация'
    )
    experience = forms.IntegerField(required=False, label='Опыт работы (лет)')
    bio = forms.CharField(widget=forms.Textarea, required=False, label='О себе')

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

class UserUpdateForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['phone']