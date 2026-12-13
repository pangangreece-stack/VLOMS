import os
import secrets
from django.http import HttpResponse
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Sum, Count, DecimalField, Value
from django.db.models.functions import Coalesce
from .models import User, Ordinance, Violator, Vehicle, Location, ViolationTicket, TicketSequence, Payment
from .forms import ViolationTicketForm, PaymentForm, RegistrationForm, OrdinanceForm
from decimal import Decimal
import calendar
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt


def home(request):
    return render(request, 'home.html')


def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your account has been created successfully. Please wait for admin approval before logging in.'
            )

            return redirect('login')

    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            if user.account_status != 'Approved':
                messages.error(request, 'Your account is not yet approved.')
                return redirect('login')

            auth_login(request, user)

            if user.role == 'Admin':
                return redirect('admin_dashboard')
            elif user.role == 'Officer':
                return redirect('officer_dashboard')
            else:
                return redirect('home')

        messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')

@csrf_exempt
@require_POST
def setup_admin(request):
    expected_token = os.environ.get('ADMIN_SETUP_TOKEN')
    supplied_token = request.headers.get('X-Admin-Setup-Token', '')

    if not expected_token or not secrets.compare_digest(
        supplied_token, expected_token
    ):
        return HttpResponse('Unauthorized', status=401)

    username = 'admin'
    password = os.environ.get('ADMIN_SETUP_PASSWORD')

    if not password:
        return HttpResponse(
            'ADMIN_SETUP_PASSWORD is not configured.',
            status=500
        )

    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'role': 'Admin',
            'account_status': 'Approved',
            'is_staff': True,
            'is_superuser': True,
            'is_active': True,
        }
    )

    if created:
        user.set_password(password)
        user.save()
    else:
        user.role = 'Admin'
        user.account_status = 'Approved'
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.save()

    return HttpResponse('Admin account successfully configured.')


@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    current_year = timezone.localdate().year

    year_records = ViolationTicket.objects.exclude(
        violation_date__isnull=True
    ).order_by().values_list(
        'violation_date__year', flat=True
    ).distinct()

    available_years = sorted(
        set(year_records) | {current_year},
        reverse=True
    )

    try:
        selected_year = int(request.GET.get('year', current_year))
    except (TypeError, ValueError):
        selected_year = current_year

    if selected_year not in available_years:
        selected_year = current_year

    monthly_records = ViolationTicket.objects.filter(
        violation_date__year=selected_year
    ).exclude(
        violator__isnull=True
    ).values(
        'violation_date__month'
    ).annotate(
        total=Count('violator_id', distinct=True)
    )

    monthly_counts = {
        item['violation_date__month']: item['total']
        for item in monthly_records
    }

    monthly_violators = []

    max_count = max(monthly_counts.values(), default=0)

    for month in range(1, 13):
        count = monthly_counts.get(month, 0)

        bar_height = (
            (count / max_count) * 100
            if max_count > 0 else 0
        )

        monthly_violators.append({
            'month': calendar.month_abbr[month],
            'count': count,
            'bar_height': round(bar_height, 2),
        })

    context = {
        'total_users_pending': User.objects.filter(
            account_status='Pending'
        ).count(),

        'total_violators': Violator.objects.count(),
        'total_vehicles': Vehicle.objects.count(),
        'total_ordinances': Ordinance.objects.count(),
        'total_tickets': 0,
        'total_payments': 0,

        'available_years': available_years,
        'selected_year': selected_year,
        'monthly_violators': monthly_violators,
    }

    return render(request, 'admin_dashboard.html', context)


@login_required
def officer_dashboard(request):
    if request.user.role != 'Officer':
        raise PermissionDenied

    context = {
        'total_violators': Violator.objects.count(),
        'total_vehicles': Vehicle.objects.count(),
        'total_ordinances': Ordinance.objects.count(),
        'total_tickets': ViolationTicket.objects.count(),
    }

    return render(request, 'officer_dashboard.html', context)


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required
def user_management(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    user_list = User.objects.all().order_by('-date_joined')

    context = {
        'users': user_list,
    }

    return render(request, 'user_management.html', context)


@login_required
def update_user_status(request, user_id, status):
    if not request.user.is_superuser:
        raise PermissionDenied

    if request.method != 'POST':
        return redirect('user_management')

    if status not in ['Approved', 'Rejected']:
        raise PermissionDenied

    target_user = get_object_or_404(User, id=user_id)

    if target_user.is_superuser:
        messages.error(
            request,
            'Administrator accounts cannot be modified here.'
        )

    elif target_user.account_status != 'Pending':
        messages.warning(
            request,
            'This account has already been processed.'
        )

    else:
        target_user.account_status = status
        target_user.save(update_fields=['account_status'])

        messages.success(
            request,
            f'{target_user.username} account has been {status.lower()} successfully.'
        )

    return redirect('user_management')


# DELETE USER ACCOUNT
@login_required
def delete_user(request, user_id):
    if not request.user.is_superuser:
        raise PermissionDenied

    if request.method != 'POST':
        return redirect('user_management')

    target_user = get_object_or_404(User, id=user_id)

    if target_user.is_superuser:
        messages.error(
            request,
            'Administrator accounts cannot be deleted.'
        )

    elif target_user.id == request.user.id:
        messages.error(
            request,
            'You cannot delete your own account.'
        )

    else:
        username = target_user.username
        target_user.delete()

        messages.success(
            request,
            f'User account "{username}" deleted successfully.'
        )

    return redirect('user_management')


@login_required
def violators(request):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Officer']
    ):
        raise PermissionDenied

    violator_list = Violator.objects.all().order_by('-created_at')

    context = {
        'violators': violator_list,
    }

    return render(request, 'violators.html', context)


@login_required
def vehicles(request):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Officer']
    ):
        raise PermissionDenied

    vehicle_list = Vehicle.objects.all().order_by('-created_at')

    context = {
        'vehicles': vehicle_list,
    }

    return render(request, 'vehicles.html', context)


@login_required
def ordinances(request):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Officer']
    ):
        raise PermissionDenied

    if request.method == 'POST':
        form = OrdinanceForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'New ordinance added successfully!'
            )

            return redirect('ordinances')

    else:
        form = OrdinanceForm()

    ordinance_list = Ordinance.objects.all().order_by('ordinance_number')

    context = {
        'ordinances': ordinance_list,
        'form': form,
    }

    return render(request, 'ordinances.html', context)


@login_required
def edit_ordinance(request, ordinance_id):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Officer']
    ):
        raise PermissionDenied

    ordinance = get_object_or_404(Ordinance, pk=ordinance_id)

    if request.method == 'POST':
        form = OrdinanceForm(request.POST, instance=ordinance)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Ordinance updated successfully!'
            )

            return redirect('ordinances')

    else:
        form = OrdinanceForm(instance=ordinance)

    context = {
        'form': form,
        'ordinance': ordinance,
    }

    return render(request, 'edit_ordinance.html', context)


@login_required
def delete_ordinance(request, ordinance_id):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Officer']
    ):
        raise PermissionDenied

    ordinance = get_object_or_404(Ordinance, pk=ordinance_id)

    if request.method == 'POST':
        ordinance.delete()

        messages.success(
            request,
            'Ordinance deleted successfully!'
        )

    return redirect('ordinances')


@login_required
def locations(request):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Officer']
    ):
        raise PermissionDenied

    location_list = Location.objects.all().order_by('barangay')

    context = {
        'locations': location_list,
    }

    return render(request, 'locations.html', context)


@login_required
def violation_tickets(request):
    if not (
        request.user.is_superuser
        or request.user.role == 'Officer'
    ):
        raise PermissionDenied

    ticket_list = ViolationTicket.objects.all().order_by('-violation_date')

    context = {
        'tickets': ticket_list,
        'form': ViolationTicketForm(),
        'open_modal': False,
    }

    return render(request, 'violation_tickets.html', context)


@login_required
def issue_ticket(request):
    if not (
        request.user.is_superuser
        or request.user.role == 'Officer'
    ):
        raise PermissionDenied

    if request.method == 'POST':
        form = ViolationTicketForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                ticket = form.save(commit=False)

                sequence, created = TicketSequence.objects.get_or_create(
                    pk=1,
                    defaults={'next_number': 1}
                )

                next_number = sequence.next_number
                ticket.ticket_number = f"VO-{next_number:04d}"

                sequence.next_number += 1
                sequence.save()

                ticket.officer = request.user
                ticket.penalty_amount = ticket.ordinance.penalty_amount
                ticket.status = 'Unpaid'
                ticket.save()

            messages.success(
                request,
                f"Violation ticket {ticket.ticket_number} created successfully!"
            )

            return redirect('violation_tickets')

        ticket_list = ViolationTicket.objects.all().order_by('-violation_date')

        context = {
            'tickets': ticket_list,
            'form': form,
            'open_modal': True,
        }

        return render(request, 'violation_tickets.html', context)

    return redirect('violation_tickets')


@login_required
def ticket_details(request, ticket_id):
    if not (
        request.user.is_superuser
        or request.user.role == 'Officer'
    ):
        raise PermissionDenied

    ticket = get_object_or_404(
        ViolationTicket,
        id=ticket_id
    )

    context = {
        'ticket': ticket,
    }

    return render(request, 'ticket_details.html', context)


@login_required
def payments(request):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Staff']
    ):
        raise PermissionDenied

    ticket_list = ViolationTicket.objects.annotate(
        total_paid=Coalesce(
            Sum('payments__amount_paid'),
            Value(0),
            output_field=DecimalField(max_digits=10, decimal_places=2)
        )
    ).order_by('-violation_date')

    for ticket in ticket_list:
        ticket.balance = ticket.penalty_amount - ticket.total_paid

    context = {
        'tickets': ticket_list,
    }

    return render(request, 'payments.html', context)


@login_required
def record_payment(request, ticket_id):
    if not (
        request.user.is_superuser
        or request.user.role in ['Admin', 'Staff']
    ):
        raise PermissionDenied

    ticket = get_object_or_404(ViolationTicket, id=ticket_id)

    if ticket.status == 'Cancelled':
        messages.error(
            request,
            'Cancelled tickets cannot receive payments.'
        )
        return redirect('payments')

    if request.method == 'POST':
        form = PaymentForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                ticket = ViolationTicket.objects.select_for_update().get(
                    id=ticket_id
                )

                if ticket.status == 'Cancelled':
                    messages.error(
                        request,
                        'Cancelled tickets cannot receive payments.'
                    )
                    return redirect('payments')

                total_paid = ticket.payments.aggregate(
                    total=Sum('amount_paid')
                )['total'] or Decimal('0.00')

                balance = ticket.penalty_amount - total_paid
                amount = form.cleaned_data['amount_paid']

                if amount > balance:
                    form.add_error(
                        'amount_paid',
                        f'Payment cannot exceed the remaining balance of ₱{balance:,.2f}.'
                    )
                else:
                    payment = form.save(commit=False)
                    payment.ticket = ticket
                    payment.received_by = request.user
                    payment.save()

                    new_total_paid = total_paid + amount

                    if new_total_paid >= ticket.penalty_amount:
                        ticket.status = 'Paid'
                    elif new_total_paid > 0:
                        ticket.status = 'Partially Paid'
                    else:
                        ticket.status = 'Unpaid'

                    ticket.save(update_fields=['status'])

                    messages.success(
                        request,
                        f'Payment of ₱{amount:,.2f} recorded successfully for {ticket.ticket_number}.'
                    )

                    return redirect('payments')

    else:
        form = PaymentForm()

    total_paid = ticket.payments.aggregate(
        total=Sum('amount_paid')
    )['total'] or Decimal('0.00')

    balance = ticket.penalty_amount - total_paid

    context = {
        'form': form,
        'ticket': ticket,
        'total_paid': total_paid,
        'balance': balance,
    }

    return render(request, 'record_payment.html', context)


@login_required
def payment_history(request, ticket_id):
    ticket = get_object_or_404(Payment.ticket.field.related_model, id=ticket_id) if False else get_object_or_404(ViolationTicket, id=ticket_id)

    payment_list = Payment.objects.filter(
        ticket=ticket
    ).select_related('received_by').order_by('-payment_date')

    total_paid = payment_list.aggregate(
        total=Sum('amount_paid')
    )['total'] or Decimal('0.00')

    context = {
        'ticket': ticket,
        'payments': payment_list,
        'total_paid': total_paid,
        'balance': ticket.penalty_amount - total_paid,
    }

    if request.GET.get('modal') == '1':
        return render(request, 'payment_history_modal.html', context)

    return render(request, 'payment_history.html', context)


@login_required
def payment_receipt(request, payment_id):
    if not (
        request.user.is_superuser
        or request.user.role in ['Officer', 'Staff']
    ):
        raise PermissionDenied

    payment = get_object_or_404(Payment, id=payment_id)

    context = {
        'payment': payment
    }

    return render(request, 'payment_receipt.html', context)


@login_required
def reports(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    from datetime import date
    from calendar import month_name

    today = timezone.localdate()

    report_type = request.GET.get('type', 'daily')
    selected_date = today
    selected_month = today.month
    selected_year = today.year

    ticket_filters = {}
    payment_filters = {}

    if report_type == 'daily':
        date_value = request.GET.get('date', today.isoformat())

        try:
            selected_date = date.fromisoformat(date_value)
        except (ValueError, TypeError):
            selected_date = today

        ticket_filters['violation_date__date'] = selected_date
        payment_filters['payment_date__date'] = selected_date

    elif report_type == 'monthly':
        try:
            selected_month = int(request.GET.get('month', today.month))
            selected_year = int(request.GET.get('year', today.year))

            if selected_month not in range(1, 13):
                raise ValueError

        except (ValueError, TypeError):
            selected_month = today.month
            selected_year = today.year

        ticket_filters['violation_date__year'] = selected_year
        ticket_filters['violation_date__month'] = selected_month

        payment_filters['payment_date__year'] = selected_year
        payment_filters['payment_date__month'] = selected_month

    elif report_type == 'yearly':
        try:
            selected_year = int(request.GET.get('year', today.year))
        except (ValueError, TypeError):
            selected_year = today.year

        ticket_filters['violation_date__year'] = selected_year
        payment_filters['payment_date__year'] = selected_year

    else:
        report_type = 'daily'
        selected_date = today
        ticket_filters['violation_date__date'] = selected_date
        payment_filters['payment_date__date'] = selected_date

    tickets = ViolationTicket.objects.filter(
        **ticket_filters
    ).select_related(
        'violator', 'ordinance', 'vehicle', 'officer'
    ).annotate(
        total_paid=Coalesce(
            Sum('payments__amount_paid'),
            Value(Decimal('0.00')),
            output_field=DecimalField(max_digits=10, decimal_places=2)
        )
    ).order_by('-violation_date')

    payments = Payment.objects.filter(
        **payment_filters
    ).select_related('ticket', 'received_by', 'ticket__violator')

    active_tickets = tickets.exclude(status='Cancelled')

    total_tickets = tickets.count()
    paid_tickets = tickets.filter(status='Paid').count()
    partial_tickets = tickets.filter(status='Partially Paid').count()
    unpaid_tickets = tickets.filter(status='Unpaid').count()
    cancelled_tickets = tickets.filter(status='Cancelled').count()

    total_penalties = active_tickets.aggregate(
        total=Sum('penalty_amount')
    )['total'] or Decimal('0.00')

    total_paid_to_date = sum(
        (ticket.total_paid for ticket in active_tickets),
        Decimal('0.00')
    )

    total_balance = total_penalties - total_paid_to_date

    total_collections = payments.aggregate(
        total=Sum('amount_paid')
    )['total'] or Decimal('0.00')

    ordinance_breakdown = active_tickets.values(
        'ordinance__ordinance_number',
        'ordinance__violation_name'
    ).annotate(
        total=Count('id')
    ).order_by('-total')

    context = {
        'report_type': report_type,
        'selected_date': selected_date,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'month_choices': [(i, month_name[i]) for i in range(1, 13)],

        'tickets': tickets,
        'payments': payments,
        'ordinance_breakdown': ordinance_breakdown,

        'total_tickets': total_tickets,
        'paid_tickets': paid_tickets,
        'partial_tickets': partial_tickets,
        'unpaid_tickets': unpaid_tickets,
        'cancelled_tickets': cancelled_tickets,

        'total_penalties': total_penalties,
        'total_paid_to_date': total_paid_to_date,
        'total_balance': total_balance,
        'total_collections': total_collections,
    }

    return render(request, 'reports.html', context)
