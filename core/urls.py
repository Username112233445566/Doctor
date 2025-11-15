from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth.views import LogoutView
from appointments import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
    path('', include('appointments.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    
    path('accounts/logout/confirm/', TemplateView.as_view(template_name='registration/logout_confirm.html'), name='logout_confirm'),
    path('accounts/logout/', LogoutView.as_view(next_page='/'), name='logout'),
]