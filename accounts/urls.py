
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('temporary-admin-setup/', views.setup_admin, name='setup_admin'),
    path('register/', views.register, name='register'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('officer-dashboard/', views.officer_dashboard, name='officer_dashboard'),

    path('violators/', views.violators, name='violators'),
    path('vehicles/', views.vehicles, name='vehicles'),

    path('ordinances/', views.ordinances, name='ordinances'),
    path('edit-ordinance/<int:ordinance_id>/', views.edit_ordinance, name='edit_ordinance'),
    path('delete-ordinance/<int:ordinance_id>/', views.delete_ordinance, name='delete_ordinance'),

    path('locations/', views.locations, name='locations'),

    path('violation-tickets/', views.violation_tickets, name='violation_tickets'),
    path('issue-ticket/', views.issue_ticket, name='issue_ticket'),
    path('ticket-details/<int:ticket_id>/', views.ticket_details, name='ticket_details'),

    path('payments/', views.payments, name='payments'),
    path('record-payment/<int:ticket_id>/', views.record_payment, name='record_payment'),
    path('payment-history/<int:ticket_id>/', views.payment_history, name='payment_history'),
    path('payment-receipt/<int:payment_id>/', views.payment_receipt, name='payment_receipt'),

    # User Management
    path('user-management/', views.user_management, name='user_management'),
    path('approve-user/<int:user_id>/', views.update_user_status, {'status': 'Approved'}, name='approve_user'),
    path('reject-user/<int:user_id>/', views.update_user_status, {'status': 'Rejected'}, name='reject_user'),
    path('user-management/delete/<int:user_id>/', views.delete_user, name='delete_user'),

    path('reports/', views.reports, name='reports'),

    path('logout/', views.user_logout, name='logout'),
]
