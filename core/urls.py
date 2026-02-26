from django.urls import path
from core import views
from django.contrib.auth import views as auth_views

urlpatterns = [

    # Home
    path("login/", views.login_view, name="login"),
    path("menu/", views.menu, name="menu"),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('register/', views.register, name='register'),
    path('predictive/', views.predictive, name='predictive'),
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    # Machine
    path('machine_list/', views.machine_list, name='machine_list'),
    path('machine/<int:id>/', views.machine_detail, name='machine_detail'),
    path('add_machine/', views.add_machine, name='add_machine'),
    path('machinehealth/', views.machinehealth, name='machinehealth'),
    path('reportissue/', views.reportissue, name='reportissue'),
    # Maintenance
    path('schedule/', views.schedule, name='schedule'),
    path('maintainance_history/<int:machine_id>/', views.maintainance_history, name='maintainance_history'),
    path('maintainancealert/', views.maintainancealert, name='maintainancealert'),
    
]
