
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    ROLE_CHOICES = [
        ('Admin', 'Admin'),
        ('Officer', 'Officer'),
        ('Staff', 'Staff'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Inactive', 'Inactive'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='Staff'
    )

    account_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    def __str__(self):
        return self.username

class Ordinance(models.Model):

    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    ordinance_number = models.CharField(max_length=50, unique=True)
    violation_name = models.CharField(max_length=150)
    description = models.TextField()
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Active'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ordinance_number


class Violator(models.Model):

    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100)
    suffix = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField()
    contact_number = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Vehicle(models.Model):

    vehicle_id = models.AutoField(primary_key=True)
    plate_number = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=50)
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    color = models.CharField(max_length=30, blank=True, null=True)
    registration_status = models.CharField(max_length=30)
    registration_expiry = models.DateField(blank=True, null=True)
    franchise_number = models.CharField(max_length=50, blank=True, null=True)
    franchise_status = models.CharField(max_length=30, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.plate_number


class Location(models.Model):
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Inactive', 'Inactive'),
    ]

    location_name = models.CharField(max_length=150)
    barangay = models.CharField(max_length=100)
    municipality = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Active'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.location_name} - {self.barangay}"



class ViolationTicket(models.Model):
    STATUS_CHOICES = [
        ('Unpaid', 'Unpaid'),
        ('Partially Paid', 'Partially Paid'),
        ('Paid', 'Paid'),
        ('Cancelled', 'Cancelled'),
    ]

    ticket_number = models.CharField(max_length=50, unique=True)

    violator = models.ForeignKey(
        Violator,
        on_delete=models.PROTECT,
        related_name='violation_tickets'
    )

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name='violation_tickets'
    )

    ordinance = models.ForeignKey(
        Ordinance,
        on_delete=models.PROTECT,
        related_name='violation_tickets'
    )

    officer = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='issued_tickets'
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name='violation_tickets'
    )

    violation_date = models.DateTimeField()
    penalty_amount = models.DecimalField(max_digits=10, decimal_places=2)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Unpaid'
    )

    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.ticket_number

    
class TicketSequence(models.Model):
    next_number = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"Next Ticket Number: {self.next_number}"


class Payment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('Cash', 'Cash'),
        ('GCash', 'GCash'),
        ('Bank Transfer', 'Bank Transfer'),
    ]

    ticket = models.ForeignKey(
        ViolationTicket,
        on_delete=models.PROTECT,
        related_name='payments'
    )
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(
        max_length=30,
        choices=PAYMENT_METHOD_CHOICES,
        default='Cash'
    )
    received_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='received_payments'
    )
    payment_date = models.DateTimeField(auto_now_add=True)
    reference_number = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )
    remarks = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Payment for {self.ticket.ticket_number} - ₱{self.amount_paid}"
