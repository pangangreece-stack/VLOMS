
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Ordinance, Violator, Vehicle, Location, ViolationTicket, Payment


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'role',
        'account_status',
        'is_staff',
        'is_active',
    )

    list_filter = (
        'role',
        'account_status',
        'is_staff',
        'is_active',
    )

    search_fields = (
        'username',
        'email',
    )

    ordering = ('username',)

    fieldsets = UserAdmin.fieldsets + (
        ('VLOMS Information', {
            'fields': ('role', 'account_status'),
        }),
    )

@admin.register(Ordinance)
class OrdinanceAdmin(admin.ModelAdmin):

    list_display = (
        'ordinance_number',
        'violation_name',
        'penalty_amount',
        'status',
        'created_at',
    )

    list_filter = ('status',)

    search_fields = (
        'ordinance_number',
        'violation_name',
    )

    ordering = ('ordinance_number',)

@admin.register(Violator)
class ViolatorAdmin(admin.ModelAdmin):

    list_display = (
        'first_name',
        'middle_name',
        'last_name',
        'suffix',
        'contact_number',
        'created_at',
    )

    search_fields = (
        'first_name',
        'middle_name',
        'last_name',
        'contact_number',
    )

    ordering = ('last_name', 'first_name')

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):

    list_display = (
        'plate_number',
        'vehicle_type',
        'make',
        'model',
        'color',
        'registration_status',
        'registration_expiry',
    )

    list_filter = (
        'vehicle_type',
        'registration_status',
    )

    search_fields = (
        'plate_number',
        'make',
        'model',
    )

    ordering = ('plate_number',)

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = (
        'location_name',
        'barangay',
        'municipality',
        'status',
        'created_at',
    )

    list_filter = ('status', 'municipality', 'barangay')
    search_fields = ('location_name', 'barangay', 'municipality')

@admin.register(ViolationTicket)
class ViolationTicketAdmin(admin.ModelAdmin):
    list_display = (
        'ticket_number',
        'violator',
        'vehicle',
        'ordinance',
        'officer',
        'location',
        'violation_date',
        'penalty_amount',
        'status',
    )

    list_filter = ('status', 'violation_date', 'ordinance')

    search_fields = (
        'ticket_number',
        'violator__first_name',
        'violator__last_name',
        'vehicle__plate_number',
    )

    ordering = ('-violation_date',)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'ticket',
        'amount_paid',
        'payment_method',
        'received_by',
        'payment_date',
    )

    list_filter = (
        'payment_method',
        'payment_date',
    )

    search_fields = (
        'ticket__ticket_number',
        'ticket__violator__first_name',
        'ticket__violator__last_name',
        'received_by__username',
        'reference_number',
    )

    ordering = ('-payment_date',)