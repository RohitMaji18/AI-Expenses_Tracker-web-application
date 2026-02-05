from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import UserLoginForm

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
   path('login/', auth_views.LoginView.as_view(
        template_name='expenses/login.html', 
        authentication_form=UserLoginForm
        ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('add/', views.add_transaction, name='add_transaction'),
    path('update/<int:pk>/', views.update_transaction, name='update_transaction'),
    path('delete/<int:pk>/', views.delete_transaction, name='delete_transaction'),
    # 1. Settings Page (Name + DP)
    path('settings/', views.settings_page, name='settings'),

    # 2. Password Change (Django ka built-in magic)
    path('password-change/', 
         auth_views.PasswordChangeView.as_view(template_name='expenses/password_change.html', success_url='/settings/'), 
         name='password_change'),
    path('ai-advice/', views.get_ai_advice, name='get_ai_advice'),     
]