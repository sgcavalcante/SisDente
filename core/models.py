from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils import timezone


class OdontologistManager(BaseUserManager):
    """Manager para o modelo customizado de usuário Odontologist."""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('O email é obrigatório')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class Odontologist(AbstractUser):
    """Modelo de usuário customizado para profissionais odontólogos."""
    
    username = None
    email = models.EmailField('Email', unique=True)
    name = models.CharField('Nome Completo', max_length=255)
    phone = models.CharField('Telefone', max_length=20, blank=True, null=True)
    cro = models.CharField('CRO', max_length=20, blank=True, null=True)
    specialty = models.CharField('Especialidade', max_length=100, blank=True, null=True)
    clinic_name = models.CharField('Nome da Clínica', max_length=255, blank=True, null=True)
    clinic_address = models.TextField('Endereço da Clínica', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    objects = OdontologistManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']
    
    class Meta:
        verbose_name = 'Odontologista'
        verbose_name_plural = 'Odontologistas'
    
    def __str__(self):
        return self.name or self.email


class Patient(models.Model):
    """Modelo para pacientes."""
    
    GENDER_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
        ('O', 'Outro'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='patients')
    name = models.CharField('Nome Completo', max_length=255)
    email = models.EmailField('Email', blank=True, null=True)
    phone = models.CharField('Telefone', max_length=20, blank=True, null=True)
    cpf = models.CharField('CPF', max_length=14, blank=True, null=True)
    birth_date = models.DateField('Data de Nascimento', blank=True, null=True)
    gender = models.CharField('Gênero', max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    address = models.TextField('Endereço', blank=True, null=True)
    city = models.CharField('Cidade', max_length=100, blank=True, null=True)
    state = models.CharField('Estado', max_length=2, blank=True, null=True)
    zip_code = models.CharField('CEP', max_length=10, blank=True, null=True)
    medical_history = models.TextField('Histórico Médico', blank=True, null=True)
    allergies = models.TextField('Alergias', blank=True, null=True)
    medications = models.TextField('Medicamentos em Uso', blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Paciente'
        verbose_name_plural = 'Pacientes'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Procedure(models.Model):
    """Modelo para procedimentos odontológicos."""
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='procedures')
    name = models.CharField('Nome do Procedimento', max_length=255)
    description = models.TextField('Descrição', blank=True, null=True)
    default_price = models.DecimalField('Preço Padrão', max_digits=10, decimal_places=2)
    duration_minutes = models.IntegerField('Duração (minutos)', default=30)
    category = models.CharField('Categoria', max_length=100, blank=True, null=True)
    is_active = models.BooleanField('Ativo', default=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Procedimento'
        verbose_name_plural = 'Procedimentos'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Appointment(models.Model):
    """Modelo para agendamentos."""
    
    STATUS_CHOICES = [
        ('agendado', 'Agendado'),
        ('confirmado', 'Confirmado'),
        ('em_atendimento', 'Em Atendimento'),
        ('concluido', 'Concluído'),
        ('cancelado', 'Cancelado'),
        ('faltou', 'Faltou'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='appointments')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    procedure = models.ForeignKey(Procedure, on_delete=models.SET_NULL, related_name='appointments', blank=True, null=True)
    appointment_date = models.DateField('Data')
    appointment_time = models.TimeField('Horário')
    duration_minutes = models.IntegerField('Duração (minutos)', default=30)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='agendado')
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Agendamento'
        verbose_name_plural = 'Agendamentos'
        ordering = ['-appointment_date', '-appointment_time']
    
    def __str__(self):
        return f"{self.patient.name} - {self.appointment_date} {self.appointment_time}"


class Budget(models.Model):
    """Modelo para orçamentos."""
    
    STATUS_CHOICES = [
        ('rascunho', 'Rascunho'),
        ('enviado', 'Enviado'),
        ('aprovado', 'Aprovado'),
        ('rejeitado', 'Rejeitado'),
        ('em_andamento', 'Em Andamento'),
        ('concluido', 'Concluído'),
        ('cancelado', 'Cancelado'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='budgets')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='budgets')
    title = models.CharField('Título', max_length=255)
    description = models.TextField('Descrição', blank=True, null=True)
    total_value = models.DecimalField('Valor Total', max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField('Desconto', max_digits=10, decimal_places=2, default=0)
    final_value = models.DecimalField('Valor Final', max_digits=10, decimal_places=2, default=0)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='rascunho')
    valid_until = models.DateField('Válido até', blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Orçamento'
        verbose_name_plural = 'Orçamentos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.patient.name}"
    
    def calculate_totals(self):
        total = sum(item.total_price for item in self.items.all())
        self.total_value = total
        self.final_value = total - self.discount
        self.save()


class BudgetItem(models.Model):
    """Modelo para itens do orçamento."""
    
    budget = models.ForeignKey(Budget, on_delete=models.CASCADE, related_name='items')
    procedure = models.ForeignKey(Procedure, on_delete=models.SET_NULL, related_name='budget_items', blank=True, null=True)
    description = models.CharField('Descrição', max_length=255)
    tooth = models.CharField('Dente', max_length=10, blank=True, null=True)
    quantity = models.IntegerField('Quantidade', default=1)
    unit_price = models.DecimalField('Preço Unitário', max_digits=10, decimal_places=2)
    total_price = models.DecimalField('Preço Total', max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = 'Item do Orçamento'
        verbose_name_plural = 'Itens do Orçamento'
    
    def __str__(self):
        return f"{self.description} - {self.budget.title}"
    
    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class TreatmentPlan(models.Model):
    """Modelo para planos de tratamento."""
    
    STATUS_CHOICES = [
        ('ativo', 'Ativo'),
        ('concluido', 'Concluído'),
        ('cancelado', 'Cancelado'),
        ('pausado', 'Pausado'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='treatment_plans')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='treatment_plans')
    budget = models.ForeignKey(Budget, on_delete=models.SET_NULL, related_name='treatment_plans', blank=True, null=True)
    title = models.CharField('Título', max_length=255)
    description = models.TextField('Descrição', blank=True, null=True)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='ativo')
    start_date = models.DateField('Data de Início', blank=True, null=True)
    expected_end_date = models.DateField('Previsão de Término', blank=True, null=True)
    actual_end_date = models.DateField('Data de Conclusão', blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Plano de Tratamento'
        verbose_name_plural = 'Planos de Tratamento'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.patient.name}"


class TreatmentPlanItem(models.Model):
    """Modelo para itens do plano de tratamento."""
    
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('agendado', 'Agendado'),
        ('em_andamento', 'Em Andamento'),
        ('concluido', 'Concluído'),
        ('cancelado', 'Cancelado'),
    ]
    
    treatment_plan = models.ForeignKey(TreatmentPlan, on_delete=models.CASCADE, related_name='items')
    procedure = models.ForeignKey(Procedure, on_delete=models.SET_NULL, related_name='treatment_items', blank=True, null=True)
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, related_name='treatment_items', blank=True, null=True)
    description = models.CharField('Descrição', max_length=255)
    tooth = models.CharField('Dente', max_length=10, blank=True, null=True)
    order = models.IntegerField('Ordem', default=0)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='pendente')
    scheduled_date = models.DateField('Data Agendada', blank=True, null=True)
    completed_date = models.DateField('Data de Conclusão', blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    
    class Meta:
        verbose_name = 'Item do Plano de Tratamento'
        verbose_name_plural = 'Itens do Plano de Tratamento'
        ordering = ['order']
    
    def __str__(self):
        return f"{self.description} - {self.treatment_plan.title}"


class PaymentPlan(models.Model):
    """Modelo para planos de pagamento."""
    
    STATUS_CHOICES = [
        ('ativo', 'Ativo'),
        ('quitado', 'Quitado'),
        ('cancelado', 'Cancelado'),
        ('inadimplente', 'Inadimplente'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('dinheiro', 'Dinheiro'),
        ('pix', 'PIX'),
        ('cartao_credito', 'Cartão de Crédito'),
        ('cartao_debito', 'Cartão de Débito'),
        ('boleto', 'Boleto'),
        ('transferencia', 'Transferência'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='payment_plans')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='payment_plans')
    budget = models.ForeignKey(Budget, on_delete=models.SET_NULL, related_name='payment_plans', blank=True, null=True)
    total_value = models.DecimalField('Valor Total', max_digits=10, decimal_places=2)
    number_of_installments = models.IntegerField('Número de Parcelas')
    installment_value = models.DecimalField('Valor da Parcela', max_digits=10, decimal_places=2)
    payment_method = models.CharField('Forma de Pagamento', max_length=20, choices=PAYMENT_METHOD_CHOICES)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='ativo')
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Plano de Pagamento'
        verbose_name_plural = 'Planos de Pagamento'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Plano {self.id} - {self.patient.name}"


class PaymentInstallment(models.Model):
    """Modelo para parcelas do plano de pagamento."""
    
    STATUS_CHOICES = [
        ('pendente', 'Pendente'),
        ('pago', 'Pago'),
        ('atrasado', 'Atrasado'),
        ('cancelado', 'Cancelado'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('dinheiro', 'Dinheiro'),
        ('pix', 'PIX'),
        ('cartao_credito', 'Cartão de Crédito'),
        ('cartao_debito', 'Cartão de Débito'),
        ('boleto', 'Boleto'),
        ('transferencia', 'Transferência'),
    ]
    
    payment_plan = models.ForeignKey(PaymentPlan, on_delete=models.CASCADE, related_name='installments')
    installment_number = models.IntegerField('Número da Parcela')
    value = models.DecimalField('Valor', max_digits=10, decimal_places=2)
    due_date = models.DateField('Data de Vencimento')
    paid_date = models.DateField('Data de Pagamento', blank=True, null=True)
    paid_value = models.DecimalField('Valor Pago', max_digits=10, decimal_places=2, blank=True, null=True)
    payment_method = models.CharField('Forma de Pagamento', max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, null=True)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='pendente')
    
    class Meta:
        verbose_name = 'Parcela'
        verbose_name_plural = 'Parcelas'
        ordering = ['installment_number']
    
    def __str__(self):
        return f"Parcela {self.installment_number}/{self.payment_plan.number_of_installments}"


class FinancialTransaction(models.Model):
    """Modelo para transações financeiras."""
    
    TYPE_CHOICES = [
        ('receita', 'Receita'),
        ('despesa', 'Despesa'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('dinheiro', 'Dinheiro'),
        ('pix', 'PIX'),
        ('cartao_credito', 'Cartão de Crédito'),
        ('cartao_debito', 'Cartão de Débito'),
        ('boleto', 'Boleto'),
        ('transferencia', 'Transferência'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='financial_transactions')
    patient = models.ForeignKey(Patient, on_delete=models.SET_NULL, related_name='financial_transactions', blank=True, null=True)
    payment_installment = models.ForeignKey(PaymentInstallment, on_delete=models.SET_NULL, related_name='transactions', blank=True, null=True)
    type = models.CharField('Tipo', max_length=10, choices=TYPE_CHOICES)
    category = models.CharField('Categoria', max_length=100)
    description = models.CharField('Descrição', max_length=255)
    value = models.DecimalField('Valor', max_digits=10, decimal_places=2)
    transaction_date = models.DateField('Data da Transação')
    payment_method = models.CharField('Forma de Pagamento', max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Transação Financeira'
        verbose_name_plural = 'Transações Financeiras'
        ordering = ['-transaction_date', '-created_at']
    
    def __str__(self):
        return f"{self.type} - {self.description} - R$ {self.value}"


class ExpenseCategory(models.Model):
    """Modelo para categorias de despesas."""
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='expense_categories')
    name = models.CharField('Nome', max_length=100)
    description = models.TextField('Descrição', blank=True, null=True)
    color = models.CharField('Cor', max_length=7, default='#6b7280')
    
    class Meta:
        verbose_name = 'Categoria de Despesa'
        verbose_name_plural = 'Categorias de Despesa'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Consultation(models.Model):
    """Modelo para consultas/atendimentos."""
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='consultations')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='consultations')
    appointment = models.ForeignKey(Appointment, on_delete=models.SET_NULL, related_name='consultations', blank=True, null=True)
    treatment_plan_item = models.ForeignKey(TreatmentPlanItem, on_delete=models.SET_NULL, related_name='consultations', blank=True, null=True)
    consultation_date = models.DateTimeField('Data da Consulta')
    chief_complaint = models.TextField('Queixa Principal', blank=True, null=True)
    clinical_exam = models.TextField('Exame Clínico', blank=True, null=True)
    diagnosis = models.TextField('Diagnóstico', blank=True, null=True)
    procedures_performed = models.TextField('Procedimentos Realizados', blank=True, null=True)
    prescriptions = models.TextField('Prescrições', blank=True, null=True)
    recommendations = models.TextField('Recomendações', blank=True, null=True)
    next_steps = models.TextField('Próximos Passos', blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Consulta'
        verbose_name_plural = 'Consultas'
        ordering = ['-consultation_date']
    
    def __str__(self):
        return f"Consulta - {self.patient.name} - {self.consultation_date}"


class OdontogramTooth(models.Model):
    """Modelo para dentes do odontograma."""
    
    STATUS_CHOICES = [
        ('saudavel', 'Saudável'),
        ('carie', 'Cárie'),
        ('restaurado', 'Restaurado'),
        ('canal', 'Canal'),
        ('coroa', 'Coroa'),
        ('implante', 'Implante'),
        ('extracao_indicada', 'Extração Indicada'),
        ('extraido', 'Extraído'),
        ('ausente', 'Ausente'),
        ('protese', 'Prótese'),
        ('fratura', 'Fratura'),
        ('sensibilidade', 'Sensibilidade'),
    ]
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='odontogram_teeth')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='odontogram_teeth')
    tooth_number = models.CharField('Número do Dente', max_length=2)
    status = models.CharField('Status', max_length=20, choices=STATUS_CHOICES, default='saudavel')
    surfaces = models.CharField('Faces Afetadas', max_length=20, blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    created_at = models.DateTimeField('Criado em', auto_now_add=True)
    updated_at = models.DateTimeField('Atualizado em', auto_now=True)
    
    class Meta:
        verbose_name = 'Dente do Odontograma'
        verbose_name_plural = 'Dentes do Odontograma'
        unique_together = ['patient', 'tooth_number', 'odontologist']
    
    def __str__(self):
        return f"Dente {self.tooth_number} - {self.patient.name}"


class OdontogramHistory(models.Model):
    """Modelo para histórico de alterações no odontograma."""
    
    odontologist = models.ForeignKey(Odontologist, on_delete=models.CASCADE, related_name='odontogram_history')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='odontogram_history')
    tooth_number = models.CharField('Número do Dente', max_length=2)
    previous_status = models.CharField('Status Anterior', max_length=20, blank=True, null=True)
    new_status = models.CharField('Novo Status', max_length=20)
    surfaces = models.CharField('Faces Afetadas', max_length=20, blank=True, null=True)
    notes = models.TextField('Observações', blank=True, null=True)
    changed_at = models.DateTimeField('Alterado em', auto_now_add=True)
    
    class Meta:
        verbose_name = 'Histórico do Odontograma'
        verbose_name_plural = 'Histórico do Odontograma'
        ordering = ['-changed_at']
    
    def __str__(self):
        return f"Dente {self.tooth_number} - {self.previous_status} -> {self.new_status}"
