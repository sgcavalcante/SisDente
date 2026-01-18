from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
import json

from .models import (
    Odontologist, Patient, Procedure, Appointment, Budget, BudgetItem,
    TreatmentPlan, TreatmentPlanItem, PaymentPlan, PaymentInstallment,
    FinancialTransaction, ExpenseCategory, Consultation, OdontogramTooth, OdontogramHistory
)
from .forms import (
    OdontologistRegistrationForm, OdontologistLoginForm, OdontologistProfileForm,
    PatientForm, ProcedureForm, AppointmentForm, BudgetForm, BudgetItemForm,
    TreatmentPlanForm, TreatmentPlanItemForm, PaymentPlanForm, PaymentInstallmentForm,
    FinancialTransactionForm, ExpenseCategoryForm, ConsultationForm, OdontogramToothForm
)


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = OdontologistRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Cadastro realizado com sucesso!')
            return redirect('dashboard')
    else:
        form = OdontologistRegistrationForm()
    
    return render(request, 'registration/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = OdontologistLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bem-vindo, {user.name}!')
            return redirect('dashboard')
    else:
        form = OdontologistLoginForm()
    
    return render(request, 'registration/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, 'Você saiu do sistema.')
    return redirect('home')


@login_required
def dashboard(request):
    today = timezone.now().date()
    start_of_month = today.replace(day=1)
    
    total_patients = Patient.objects.filter(odontologist=request.user).count()
    
    today_appointments = Appointment.objects.filter(
        odontologist=request.user,
        appointment_date=today
    ).select_related('patient', 'procedure').order_by('appointment_time')
    
    pending_budgets = Budget.objects.filter(
        odontologist=request.user,
        status__in=['rascunho', 'enviado']
    ).count()
    
    monthly_revenue = FinancialTransaction.objects.filter(
        odontologist=request.user,
        type='receita',
        transaction_date__gte=start_of_month
    ).aggregate(total=Sum('value'))['total'] or Decimal('0')
    
    monthly_expenses = FinancialTransaction.objects.filter(
        odontologist=request.user,
        type='despesa',
        transaction_date__gte=start_of_month
    ).aggregate(total=Sum('value'))['total'] or Decimal('0')
    
    upcoming_appointments = Appointment.objects.filter(
        odontologist=request.user,
        appointment_date__gte=today,
        status__in=['agendado', 'confirmado']
    ).select_related('patient', 'procedure').order_by('appointment_date', 'appointment_time')[:5]
    
    pending_installments = PaymentInstallment.objects.filter(
        payment_plan__odontologist=request.user,
        status='pendente',
        due_date__lte=today + timedelta(days=7)
    ).select_related('payment_plan__patient').order_by('due_date')[:5]
    
    context = {
        'total_patients': total_patients,
        'today_appointments': today_appointments,
        'today_appointments_count': today_appointments.count(),
        'pending_budgets': pending_budgets,
        'monthly_revenue': monthly_revenue,
        'monthly_expenses': monthly_expenses,
        'monthly_balance': monthly_revenue - monthly_expenses,
        'upcoming_appointments': upcoming_appointments,
        'pending_installments': pending_installments,
    }
    
    return render(request, 'dashboard/index.html', context)


@login_required
def patient_list(request):
    search = request.GET.get('search', '')
    patients = Patient.objects.filter(odontologist=request.user)
    
    if search:
        patients = patients.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search) |
            Q(cpf__icontains=search)
        )
    
    return render(request, 'patients/list.html', {'patients': patients, 'search': search})


@login_required
def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save(commit=False)
            patient.odontologist = request.user
            patient.save()
            messages.success(request, 'Paciente cadastrado com sucesso!')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm()
    
    return render(request, 'patients/form.html', {'form': form, 'title': 'Novo Paciente'})


@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk, odontologist=request.user)
    
    appointments = Appointment.objects.filter(patient=patient).order_by('-appointment_date')[:10]
    budgets = Budget.objects.filter(patient=patient).order_by('-created_at')[:5]
    treatment_plans = TreatmentPlan.objects.filter(patient=patient).order_by('-created_at')[:5]
    consultations = Consultation.objects.filter(patient=patient).order_by('-consultation_date')[:5]
    odontogram = OdontogramTooth.objects.filter(patient=patient, odontologist=request.user)
    
    context = {
        'patient': patient,
        'appointments': appointments,
        'budgets': budgets,
        'treatment_plans': treatment_plans,
        'consultations': consultations,
        'odontogram': {tooth.tooth_number: tooth for tooth in odontogram},
    }
    
    return render(request, 'patients/detail.html', context)


@login_required
def patient_edit(request, pk):
    patient = get_object_or_404(Patient, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paciente atualizado com sucesso!')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    
    return render(request, 'patients/form.html', {'form': form, 'title': 'Editar Paciente', 'patient': patient})


@login_required
def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        patient.delete()
        messages.success(request, 'Paciente excluído com sucesso!')
        return redirect('patient_list')
    
    return render(request, 'patients/delete.html', {'patient': patient})


@login_required
def procedure_list(request):
    procedures = Procedure.objects.filter(odontologist=request.user)
    return render(request, 'procedures/list.html', {'procedures': procedures})


@login_required
def procedure_create(request):
    if request.method == 'POST':
        form = ProcedureForm(request.POST)
        if form.is_valid():
            procedure = form.save(commit=False)
            procedure.odontologist = request.user
            procedure.save()
            messages.success(request, 'Procedimento cadastrado com sucesso!')
            return redirect('procedure_list')
    else:
        form = ProcedureForm()
    
    return render(request, 'procedures/form.html', {'form': form, 'title': 'Novo Procedimento'})


@login_required
def procedure_edit(request, pk):
    procedure = get_object_or_404(Procedure, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        form = ProcedureForm(request.POST, instance=procedure)
        if form.is_valid():
            form.save()
            messages.success(request, 'Procedimento atualizado com sucesso!')
            return redirect('procedure_list')
    else:
        form = ProcedureForm(instance=procedure)
    
    return render(request, 'procedures/form.html', {'form': form, 'title': 'Editar Procedimento'})


@login_required
def procedure_delete(request, pk):
    procedure = get_object_or_404(Procedure, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        procedure.delete()
        messages.success(request, 'Procedimento excluído com sucesso!')
        return redirect('procedure_list')
    
    return render(request, 'procedures/delete.html', {'procedure': procedure})


@login_required
def appointment_list(request):
    date_filter = request.GET.get('date', '')
    status_filter = request.GET.get('status', '')
    
    appointments = Appointment.objects.filter(odontologist=request.user).select_related('patient', 'procedure')
    
    if date_filter:
        appointments = appointments.filter(appointment_date=date_filter)
    
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    
    appointments = appointments.order_by('-appointment_date', '-appointment_time')
    
    return render(request, 'appointments/list.html', {
        'appointments': appointments,
        'date_filter': date_filter,
        'status_filter': status_filter,
    })


@login_required
def appointment_create(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST, odontologist=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.odontologist = request.user
            appointment.save()
            messages.success(request, 'Agendamento criado com sucesso!')
            return redirect('appointment_list')
    else:
        form = AppointmentForm(odontologist=request.user)
    
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Novo Agendamento'})


@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment, odontologist=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento atualizado com sucesso!')
            return redirect('appointment_list')
    else:
        form = AppointmentForm(instance=appointment, odontologist=request.user)
    
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Editar Agendamento'})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Agendamento excluído com sucesso!')
        return redirect('appointment_list')
    
    return render(request, 'appointments/delete.html', {'appointment': appointment})


@login_required
def budget_list(request):
    budgets = Budget.objects.filter(odontologist=request.user).select_related('patient')
    return render(request, 'budgets/list.html', {'budgets': budgets})


@login_required
def budget_create(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST, odontologist=request.user)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.odontologist = request.user
            budget.save()
            messages.success(request, 'Orçamento criado com sucesso!')
            return redirect('budget_detail', pk=budget.pk)
    else:
        form = BudgetForm(odontologist=request.user)
    
    return render(request, 'budgets/form.html', {'form': form, 'title': 'Novo Orçamento'})


@login_required
def budget_detail(request, pk):
    budget = get_object_or_404(Budget, pk=pk, odontologist=request.user)
    items = budget.items.all().select_related('procedure')
    procedures = Procedure.objects.filter(odontologist=request.user, is_active=True)
    
    return render(request, 'budgets/detail.html', {
        'budget': budget,
        'items': items,
        'procedures': procedures,
    })


@login_required
def budget_edit(request, pk):
    budget = get_object_or_404(Budget, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget, odontologist=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Orçamento atualizado com sucesso!')
            return redirect('budget_detail', pk=budget.pk)
    else:
        form = BudgetForm(instance=budget, odontologist=request.user)
    
    return render(request, 'budgets/form.html', {'form': form, 'title': 'Editar Orçamento'})


@login_required
def budget_delete(request, pk):
    budget = get_object_or_404(Budget, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        budget.delete()
        messages.success(request, 'Orçamento excluído com sucesso!')
        return redirect('budget_list')
    
    return render(request, 'budgets/delete.html', {'budget': budget})


@login_required
def budget_add_item(request, pk):
    budget = get_object_or_404(Budget, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        data = json.loads(request.body)
        item = BudgetItem.objects.create(
            budget=budget,
            procedure_id=data.get('procedure_id') or None,
            description=data['description'],
            tooth=data.get('tooth', ''),
            quantity=int(data.get('quantity', 1)),
            unit_price=Decimal(data['unit_price']),
            total_price=Decimal(data['unit_price']) * int(data.get('quantity', 1))
        )
        budget.calculate_totals()
        return JsonResponse({'success': True, 'item_id': item.id})
    
    return JsonResponse({'success': False})


@login_required
def budget_remove_item(request, pk, item_id):
    budget = get_object_or_404(Budget, pk=pk, odontologist=request.user)
    item = get_object_or_404(BudgetItem, pk=item_id, budget=budget)
    
    if request.method == 'POST':
        item.delete()
        budget.calculate_totals()
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})


@login_required
def treatment_plan_list(request):
    plans = TreatmentPlan.objects.filter(odontologist=request.user).select_related('patient')
    return render(request, 'treatment_plans/list.html', {'plans': plans})


@login_required
def treatment_plan_create(request):
    if request.method == 'POST':
        form = TreatmentPlanForm(request.POST, odontologist=request.user)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.odontologist = request.user
            plan.save()
            messages.success(request, 'Plano de tratamento criado com sucesso!')
            return redirect('treatment_plan_detail', pk=plan.pk)
    else:
        form = TreatmentPlanForm(odontologist=request.user)
    
    return render(request, 'treatment_plans/form.html', {'form': form, 'title': 'Novo Plano de Tratamento'})


@login_required
def treatment_plan_detail(request, pk):
    plan = get_object_or_404(TreatmentPlan, pk=pk, odontologist=request.user)
    items = plan.items.all().select_related('procedure')
    procedures = Procedure.objects.filter(odontologist=request.user, is_active=True)
    
    return render(request, 'treatment_plans/detail.html', {
        'plan': plan,
        'items': items,
        'procedures': procedures,
    })


@login_required
def treatment_plan_edit(request, pk):
    plan = get_object_or_404(TreatmentPlan, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        form = TreatmentPlanForm(request.POST, instance=plan, odontologist=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Plano de tratamento atualizado com sucesso!')
            return redirect('treatment_plan_detail', pk=plan.pk)
    else:
        form = TreatmentPlanForm(instance=plan, odontologist=request.user)
    
    return render(request, 'treatment_plans/form.html', {'form': form, 'title': 'Editar Plano de Tratamento'})


@login_required
def treatment_plan_add_item(request, pk):
    plan = get_object_or_404(TreatmentPlan, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        data = json.loads(request.body)
        item = TreatmentPlanItem.objects.create(
            treatment_plan=plan,
            procedure_id=data.get('procedure_id') or None,
            description=data['description'],
            tooth=data.get('tooth', ''),
            order=data.get('order', 0),
            status='pendente',
            scheduled_date=data.get('scheduled_date') or None,
            notes=data.get('notes', '')
        )
        return JsonResponse({'success': True, 'item_id': item.id})
    
    return JsonResponse({'success': False})


@login_required
def treatment_plan_update_item(request, pk, item_id):
    plan = get_object_or_404(TreatmentPlan, pk=pk, odontologist=request.user)
    item = get_object_or_404(TreatmentPlanItem, pk=item_id, treatment_plan=plan)
    
    if request.method == 'POST':
        data = json.loads(request.body)
        item.status = data.get('status', item.status)
        if data.get('status') == 'concluido':
            item.completed_date = timezone.now().date()
        item.save()
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})


@login_required
def payment_plan_list(request):
    plans = PaymentPlan.objects.filter(odontologist=request.user).select_related('patient', 'budget')
    return render(request, 'payment_plans/list.html', {'plans': plans})


@login_required
def payment_plan_create(request):
    if request.method == 'POST':
        form = PaymentPlanForm(request.POST, odontologist=request.user)
        if form.is_valid():
            plan = form.save(commit=False)
            plan.odontologist = request.user
            plan.installment_value = plan.total_value / plan.number_of_installments
            plan.save()
            
            first_due_date = datetime.strptime(request.POST['first_due_date'], '%Y-%m-%d').date()
            for i in range(plan.number_of_installments):
                due_date = first_due_date + timedelta(days=30 * i)
                PaymentInstallment.objects.create(
                    payment_plan=plan,
                    installment_number=i + 1,
                    value=plan.installment_value,
                    due_date=due_date
                )
            
            messages.success(request, 'Plano de pagamento criado com sucesso!')
            return redirect('payment_plan_detail', pk=plan.pk)
    else:
        form = PaymentPlanForm(odontologist=request.user)
    
    return render(request, 'payment_plans/form.html', {'form': form, 'title': 'Novo Plano de Pagamento'})


@login_required
def payment_plan_detail(request, pk):
    plan = get_object_or_404(PaymentPlan, pk=pk, odontologist=request.user)
    installments = plan.installments.all()
    
    return render(request, 'payment_plans/detail.html', {
        'plan': plan,
        'installments': installments,
    })


@login_required
def payment_plan_pay_installment(request, pk, installment_id):
    plan = get_object_or_404(PaymentPlan, pk=pk, odontologist=request.user)
    installment = get_object_or_404(PaymentInstallment, pk=installment_id, payment_plan=plan)
    
    if request.method == 'POST':
        form = PaymentInstallmentForm(request.POST, instance=installment)
        if form.is_valid():
            installment = form.save(commit=False)
            installment.status = 'pago'
            installment.save()
            
            FinancialTransaction.objects.create(
                odontologist=request.user,
                patient=plan.patient,
                payment_installment=installment,
                type='receita',
                category='Pagamento de Tratamento',
                description=f'Parcela {installment.installment_number}/{plan.number_of_installments}',
                value=installment.paid_value or installment.value,
                transaction_date=installment.paid_date or timezone.now().date(),
                payment_method=installment.payment_method
            )
            
            if not plan.installments.filter(status='pendente').exists():
                plan.status = 'quitado'
                plan.save()
            
            messages.success(request, 'Pagamento registrado com sucesso!')
            return redirect('payment_plan_detail', pk=plan.pk)
    else:
        form = PaymentInstallmentForm(instance=installment)
    
    return render(request, 'payment_plans/pay_installment.html', {
        'form': form,
        'plan': plan,
        'installment': installment,
    })


@login_required
def financial_list(request):
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    type_filter = request.GET.get('type', '')
    
    transactions = FinancialTransaction.objects.filter(odontologist=request.user)
    
    if start_date:
        transactions = transactions.filter(transaction_date__gte=start_date)
    if end_date:
        transactions = transactions.filter(transaction_date__lte=end_date)
    if type_filter:
        transactions = transactions.filter(type=type_filter)
    
    transactions = transactions.select_related('patient').order_by('-transaction_date')
    
    totals = transactions.aggregate(
        receitas=Sum('value', filter=Q(type='receita')),
        despesas=Sum('value', filter=Q(type='despesa'))
    )
    receitas = totals['receitas'] or Decimal('0')
    despesas = totals['despesas'] or Decimal('0')
    
    return render(request, 'financial/list.html', {
        'transactions': transactions,
        'start_date': start_date,
        'end_date': end_date,
        'type_filter': type_filter,
        'receitas': receitas,
        'despesas': despesas,
        'saldo': receitas - despesas,
    })


@login_required
def financial_create(request):
    if request.method == 'POST':
        form = FinancialTransactionForm(request.POST, odontologist=request.user)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.odontologist = request.user
            transaction.save()
            messages.success(request, 'Transação registrada com sucesso!')
            return redirect('financial_list')
    else:
        form = FinancialTransactionForm(odontologist=request.user)
    
    return render(request, 'financial/form.html', {'form': form, 'title': 'Nova Transação'})


@login_required
def financial_edit(request, pk):
    transaction = get_object_or_404(FinancialTransaction, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        form = FinancialTransactionForm(request.POST, instance=transaction, odontologist=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Transação atualizada com sucesso!')
            return redirect('financial_list')
    else:
        form = FinancialTransactionForm(instance=transaction, odontologist=request.user)
    
    return render(request, 'financial/form.html', {'form': form, 'title': 'Editar Transação'})


@login_required
def financial_delete(request, pk):
    transaction = get_object_or_404(FinancialTransaction, pk=pk, odontologist=request.user)
    
    if request.method == 'POST':
        transaction.delete()
        messages.success(request, 'Transação excluída com sucesso!')
        return redirect('financial_list')
    
    return render(request, 'financial/delete.html', {'transaction': transaction})


@login_required
def reports(request):
    patients = Patient.objects.filter(odontologist=request.user)
    return render(request, 'reports/index.html', {'patients': patients})


@login_required
def report_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk, odontologist=request.user)
    
    appointments = Appointment.objects.filter(patient=patient).order_by('-appointment_date')
    budgets = Budget.objects.filter(patient=patient).order_by('-created_at')
    treatment_plans = TreatmentPlan.objects.filter(patient=patient).order_by('-created_at')
    consultations = Consultation.objects.filter(patient=patient).order_by('-consultation_date')
    transactions = FinancialTransaction.objects.filter(patient=patient).order_by('-transaction_date')
    
    total_receitas = transactions.filter(type='receita').aggregate(total=Sum('value'))['total'] or Decimal('0')
    
    return render(request, 'reports/patient.html', {
        'patient': patient,
        'appointments': appointments,
        'budgets': budgets,
        'treatment_plans': treatment_plans,
        'consultations': consultations,
        'transactions': transactions,
        'total_receitas': total_receitas,
    })


@login_required
def profile(request):
    if request.method == 'POST':
        form = OdontologistProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil atualizado com sucesso!')
            return redirect('profile')
    else:
        form = OdontologistProfileForm(instance=request.user)
    
    return render(request, 'profile/index.html', {'form': form})


@login_required
def odontogram_update(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id, odontologist=request.user)
    
    if request.method == 'POST':
        data = json.loads(request.body)
        tooth_number = data['tooth_number']
        status = data['status']
        surfaces = data.get('surfaces', '')
        notes = data.get('notes', '')
        
        tooth, created = OdontogramTooth.objects.get_or_create(
            patient=patient,
            odontologist=request.user,
            tooth_number=tooth_number,
            defaults={'status': 'saudavel'}
        )
        
        OdontogramHistory.objects.create(
            odontologist=request.user,
            patient=patient,
            tooth_number=tooth_number,
            previous_status=tooth.status if not created else None,
            new_status=status,
            surfaces=surfaces,
            notes=notes
        )
        
        tooth.status = status
        tooth.surfaces = surfaces
        tooth.notes = notes
        tooth.save()
        
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})


@login_required
def odontogram_history(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id, odontologist=request.user)
    tooth_number = request.GET.get('tooth', '')
    
    history = OdontogramHistory.objects.filter(patient=patient, odontologist=request.user)
    
    if tooth_number:
        history = history.filter(tooth_number=tooth_number)
    
    history = history.order_by('-changed_at')
    
    return render(request, 'patients/odontogram_history.html', {
        'patient': patient,
        'history': history,
        'tooth_number': tooth_number,
    })
