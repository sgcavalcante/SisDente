from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth import get_user_model
from .models import (
    Patient, Procedure, Appointment, Budget, BudgetItem,
    TreatmentPlan, TreatmentPlanItem, PaymentPlan, PaymentInstallment,
    FinancialTransaction, ExpenseCategory, Consultation, OdontogramTooth
)

Odontologist = get_user_model()


class OdontologistRegistrationForm(UserCreationForm):
    """Formulário de cadastro de odontologista."""
    
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'seu@email.com'
        })
    )
    name = forms.CharField(
        label='Nome Completo',
        max_length=255,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Dr. João Silva'
        })
    )
    password1 = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': '••••••••'
        })
    )
    password2 = forms.CharField(
        label='Confirmar Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': '••••••••'
        })
    )
    cro = forms.CharField(
        label='CRO',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'CRO-SP 12345'
        })
    )
    phone = forms.CharField(
        label='Telefone',
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': '(11) 99999-9999'
        })
    )
    
    class Meta:
        model = Odontologist
        fields = ['email', 'name', 'password1', 'password2', 'cro', 'phone']


class OdontologistLoginForm(AuthenticationForm):
    """Formulário de login."""
    
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'seu@email.com',
            'autofocus': True
        })
    )
    password = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': '••••••••'
        })
    )


class OdontologistProfileForm(forms.ModelForm):
    """Formulário de edição de perfil."""
    
    class Meta:
        model = Odontologist
        fields = ['name', 'email', 'phone', 'cro', 'specialty', 'clinic_name', 'clinic_address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
            'cro': forms.TextInput(attrs={'class': 'form-input'}),
            'specialty': forms.TextInput(attrs={'class': 'form-input'}),
            'clinic_name': forms.TextInput(attrs={'class': 'form-input'}),
            'clinic_address': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }


class CustomPasswordResetForm(PasswordResetForm):
    """Formulário de recuperação de senha."""
    
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'seu@email.com'
        })
    )


class CustomSetPasswordForm(SetPasswordForm):
    """Formulário para definir nova senha."""
    
    new_password1 = forms.CharField(
        label='Nova Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': '••••••••'
        })
    )
    new_password2 = forms.CharField(
        label='Confirmar Nova Senha',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input',
            'placeholder': '••••••••'
        })
    )


class PatientForm(forms.ModelForm):
    """Formulário de paciente."""
    
    class Meta:
        model = Patient
        exclude = ['odontologist', 'created_at', 'updated_at']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'email': forms.EmailInput(attrs={'class': 'form-input'}),
            'phone': forms.TextInput(attrs={'class': 'form-input'}),
            'cpf': forms.TextInput(attrs={'class': 'form-input'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-input'}),
            'address': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'city': forms.TextInput(attrs={'class': 'form-input'}),
            'state': forms.TextInput(attrs={'class': 'form-input', 'maxlength': 2}),
            'zip_code': forms.TextInput(attrs={'class': 'form-input'}),
            'medical_history': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'allergies': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'medications': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }


class ProcedureForm(forms.ModelForm):
    """Formulário de procedimento."""
    
    class Meta:
        model = Procedure
        exclude = ['odontologist', 'created_at', 'updated_at']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'default_price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-input'}),
            'category': forms.TextInput(attrs={'class': 'form-input'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }


class AppointmentForm(forms.ModelForm):
    """Formulário de agendamento."""
    
    class Meta:
        model = Appointment
        exclude = ['odontologist', 'created_at', 'updated_at']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'procedure': forms.Select(attrs={'class': 'form-input'}),
            'appointment_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'class': 'form-input', 'type': 'time'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
    
    def __init__(self, *args, odontologist=None, **kwargs):
        super().__init__(*args, **kwargs)
        if odontologist:
            self.fields['patient'].queryset = Patient.objects.filter(odontologist=odontologist)
            self.fields['procedure'].queryset = Procedure.objects.filter(odontologist=odontologist, is_active=True)


class BudgetForm(forms.ModelForm):
    """Formulário de orçamento."""
    
    class Meta:
        model = Budget
        exclude = ['odontologist', 'total_value', 'final_value', 'created_at', 'updated_at']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'discount': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'valid_until': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
    
    def __init__(self, *args, odontologist=None, **kwargs):
        super().__init__(*args, **kwargs)
        if odontologist:
            self.fields['patient'].queryset = Patient.objects.filter(odontologist=odontologist)


class BudgetItemForm(forms.ModelForm):
    """Formulário de item do orçamento."""
    
    class Meta:
        model = BudgetItem
        exclude = ['budget', 'total_price']
        widgets = {
            'procedure': forms.Select(attrs={'class': 'form-input'}),
            'description': forms.TextInput(attrs={'class': 'form-input'}),
            'tooth': forms.TextInput(attrs={'class': 'form-input'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-input'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
        }


class TreatmentPlanForm(forms.ModelForm):
    """Formulário de plano de tratamento."""
    
    class Meta:
        model = TreatmentPlan
        exclude = ['odontologist', 'actual_end_date', 'created_at', 'updated_at']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'budget': forms.Select(attrs={'class': 'form-input'}),
            'title': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'start_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'expected_end_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
    
    def __init__(self, *args, odontologist=None, **kwargs):
        super().__init__(*args, **kwargs)
        if odontologist:
            self.fields['patient'].queryset = Patient.objects.filter(odontologist=odontologist)
            self.fields['budget'].queryset = Budget.objects.filter(odontologist=odontologist)


class TreatmentPlanItemForm(forms.ModelForm):
    """Formulário de item do plano de tratamento."""
    
    class Meta:
        model = TreatmentPlanItem
        exclude = ['treatment_plan', 'appointment', 'completed_date']
        widgets = {
            'procedure': forms.Select(attrs={'class': 'form-input'}),
            'description': forms.TextInput(attrs={'class': 'form-input'}),
            'tooth': forms.TextInput(attrs={'class': 'form-input'}),
            'order': forms.NumberInput(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'scheduled_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }


class PaymentPlanForm(forms.ModelForm):
    """Formulário de plano de pagamento."""
    
    first_due_date = forms.DateField(
        label='Data do Primeiro Vencimento',
        widget=forms.DateInput(attrs={'class': 'form-input', 'type': 'date'})
    )
    
    class Meta:
        model = PaymentPlan
        fields = ['patient', 'budget', 'total_value', 'number_of_installments', 'payment_method', 'notes']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'budget': forms.Select(attrs={'class': 'form-input'}),
            'total_value': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'number_of_installments': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
            'payment_method': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
    
    def __init__(self, *args, odontologist=None, **kwargs):
        super().__init__(*args, **kwargs)
        if odontologist:
            self.fields['patient'].queryset = Patient.objects.filter(odontologist=odontologist)
            self.fields['budget'].queryset = Budget.objects.filter(odontologist=odontologist)


class PaymentInstallmentForm(forms.ModelForm):
    """Formulário de parcela."""
    
    class Meta:
        model = PaymentInstallment
        fields = ['paid_date', 'paid_value', 'payment_method', 'status']
        widgets = {
            'paid_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'paid_value': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'payment_method': forms.Select(attrs={'class': 'form-input'}),
            'status': forms.Select(attrs={'class': 'form-input'}),
        }


class FinancialTransactionForm(forms.ModelForm):
    """Formulário de transação financeira."""
    
    class Meta:
        model = FinancialTransaction
        exclude = ['odontologist', 'payment_installment', 'created_at', 'updated_at']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'type': forms.Select(attrs={'class': 'form-input'}),
            'category': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.TextInput(attrs={'class': 'form-input'}),
            'value': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.01'}),
            'transaction_date': forms.DateInput(attrs={'class': 'form-input', 'type': 'date'}),
            'payment_method': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
    
    def __init__(self, *args, odontologist=None, **kwargs):
        super().__init__(*args, **kwargs)
        if odontologist:
            self.fields['patient'].queryset = Patient.objects.filter(odontologist=odontologist)
            self.fields['patient'].required = False


class ExpenseCategoryForm(forms.ModelForm):
    """Formulário de categoria de despesa."""
    
    class Meta:
        model = ExpenseCategory
        exclude = ['odontologist']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'color': forms.TextInput(attrs={'class': 'form-input', 'type': 'color'}),
        }


class ConsultationForm(forms.ModelForm):
    """Formulário de consulta."""
    
    class Meta:
        model = Consultation
        exclude = ['odontologist', 'created_at', 'updated_at']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-input'}),
            'appointment': forms.Select(attrs={'class': 'form-input'}),
            'treatment_plan_item': forms.Select(attrs={'class': 'form-input'}),
            'consultation_date': forms.DateTimeInput(attrs={'class': 'form-input', 'type': 'datetime-local'}),
            'chief_complaint': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'clinical_exam': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'procedures_performed': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
            'prescriptions': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'recommendations': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'next_steps': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3}),
        }
    
    def __init__(self, *args, odontologist=None, **kwargs):
        super().__init__(*args, **kwargs)
        if odontologist:
            self.fields['patient'].queryset = Patient.objects.filter(odontologist=odontologist)
            self.fields['appointment'].queryset = Appointment.objects.filter(odontologist=odontologist)
            self.fields['treatment_plan_item'].queryset = TreatmentPlanItem.objects.filter(
                treatment_plan__odontologist=odontologist
            )


class OdontogramToothForm(forms.ModelForm):
    """Formulário de dente do odontograma."""
    
    class Meta:
        model = OdontogramTooth
        fields = ['status', 'surfaces', 'notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-input'}),
            'surfaces': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'M,D,O,V,L'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }
