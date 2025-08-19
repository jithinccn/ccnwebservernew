from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),

    # Auth
    path('logout/', views.logout_view, name='logout'),

    # User management
    path('users/', views.user_management, name='user_management'),
    path('users/add/', views.add_user, name='add_user'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('users/reset_password/<int:user_id>/', views.reset_password, name='reset_password'),

    # Inventory
    path('inventory/', views.inventory_view, name='inventory'),

    path('inventory/add/', views.add_inventory, name='add_inventory'),
    
    path('inventory/export/', views.export_inventory_excel, name='export_inventory_excel'),
    path('logs/', views.show_logs, name='show_logs'),

    
]
