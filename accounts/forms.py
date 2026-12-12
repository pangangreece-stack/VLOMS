from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

User = get_user_model()
from django import forms
from .models import ViolationTicket, Violator, Vehicle, Ordinance, Location, Payment

class RegistrationForm(UserCreationForm):

    class Meta:
        model = User

        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'role',
        ]

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username'
            }),

            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter first name'
            }),

            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter last name'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address'
            }),

            'role': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['role'].choices = [
            ('Officer', 'Officer'),
            ('Staff', 'Staff'),
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        user.account_status = 'Pending'

        if commit:
            user.save()

        return user
    

class OrdinanceForm(forms.ModelForm):

    class Meta:
        model = Ordinance

        fields = [
            'ordinance_number',
            'violation_name',
            'description',
            'penalty_amount',
            'status',
        ]

        widgets = {
            'ordinance_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter ordinance number (e.g. OR-006)'
            }),

            'violation_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter violation name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter ordinance description'
            }),

            'penalty_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter penalty amount',
                'min': '0',
                'step': '0.01'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }


class ViolationTicketForm(forms.ModelForm):

    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter first name'
        })
    )

    middle_name = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter middle name (optional)'
        })
    )

    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter last name'
        })
    )

    suffix = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter suffix (optional)'
        })
    )

    address = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 2,
            'placeholder': 'Enter complete address'
        })
    )

    contact_number = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter contact number (optional)'
        })
    )

        # VEHICLE INFORMATION
    plate_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter plate number'
        })
    )

    vehicle_type = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter vehicle type'
        })
    )

    make = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter vehicle make'
        })
    )

    model = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter vehicle model'
        })
    )

    color = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter vehicle color (optional)'
        })
    )

    # LOCATION INFORMATION
    location_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter location name'
        })
    )

    barangay = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter barangay'
        })
    )

    municipality = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter municipality'
        })
    )

    class Meta:
        model = ViolationTicket

        fields = [
            'first_name',
            'middle_name',
            'last_name',
            'suffix',
            'address',
            'contact_number',
            'plate_number',
            'vehicle_type',
            'make',
            'model',
            'color',
            'location_name',
            'barangay',
            'municipality',
            'ordinance',
            'violation_date',
            'remarks',
        ]

        widgets = {
            'vehicle': forms.Select(attrs={
                'class': 'form-control'
            }),

            'ordinance': forms.Select(attrs={
                'class': 'form-control'
            }),

            'location': forms.Select(attrs={
                'class': 'form-control'
            }),

            'violation_date': forms.DateTimeInput(
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local'
                },
                format='%Y-%m-%dT%H:%M'
            ),

            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter additional remarks (optional)'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['ordinance'].queryset = Ordinance.objects.filter(
            status='Active'
        )

        self.fields['violation_date'].input_formats = [
            '%Y-%m-%dT%H:%M'
        ]

    def save(self, commit=True):
        ticket = super().save(commit=False)

        # Create Violator
        violator = Violator.objects.create(
            first_name=self.cleaned_data['first_name'],
            middle_name=self.cleaned_data['middle_name'] or None,
            last_name=self.cleaned_data['last_name'],
            suffix=self.cleaned_data['suffix'] or None,
            address=self.cleaned_data['address'],
            contact_number=self.cleaned_data['contact_number'] or None,
        )

        # Create Vehicle
        vehicle = Vehicle.objects.create(
            plate_number=self.cleaned_data['plate_number'],
            vehicle_type=self.cleaned_data['vehicle_type'],
            make=self.cleaned_data['make'],
            model=self.cleaned_data['model'],
            color=self.cleaned_data['color'] or None,
            registration_status='Not Specified',
        )

        # Create Location
        location = Location.objects.create(
            location_name=self.cleaned_data['location_name'],
            barangay=self.cleaned_data['barangay'],
            municipality=self.cleaned_data['municipality'],
            status='Active',
        )

        # Connect records to ticket
        ticket.violator = violator
        ticket.vehicle = vehicle
        ticket.location = location

        if commit:
          ticket.save()

        return ticket

class PaymentForm(forms.ModelForm):

    class Meta:
        model = Payment

        fields = [
            'amount_paid',
            'payment_method',
            'reference_number',
            'remarks',
        ]

        widgets = {
            'amount_paid': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter amount paid',
                'min': '0.01',
                'step': '0.01',
            }),

            'payment_method': forms.Select(attrs={
                'class': 'form-control'
            }),

            'reference_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter reference number (optional)'
            }),

            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter additional remarks (optional)'
            }),
        }

    def clean_amount_paid(self):
        amount = self.cleaned_data.get('amount_paid')

        if amount is None or amount <= 0:
            raise forms.ValidationError(
                'Payment amount must be greater than zero.'
            )

        return amount

class OrdinanceForm(forms.ModelForm):

    class Meta:
        model = Ordinance

        fields = [
            'ordinance_number',
            'violation_name',
            'description',
            'penalty_amount',
            'status',
        ]

        widgets = {
            'ordinance_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter ordinance number (e.g. OR-006)'
            }),

            'violation_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter violation name'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter ordinance description'
            }),

            'penalty_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter penalty amount',
                'min': '0',
                'step': '0.01'
            }),

            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
        }