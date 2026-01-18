from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Páginas públicas
    path('', views.home, name='home'),
    path('cadastro/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Recuperação de senha
    path('recuperar-senha/', auth_views.PasswordResetView.as_view(
        template_name='registration/password_reset.html',
        email_template_name='registration/password_reset_email.html',
        subject_template_name='registration/password_reset_subject.txt',
        success_url='/recuperar-senha/enviado/'
    ), name='password_reset'),
    path('recuperar-senha/enviado/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/password_reset_done.html'
    ), name='password_reset_done'),
    path('recuperar-senha/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='registration/password_reset_confirm.html',
        success_url='/recuperar-senha/concluido/'
    ), name='password_reset_confirm'),
    path('recuperar-senha/concluido/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/password_reset_complete.html'
    ), name='password_reset_complete'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Pacientes
    path('pacientes/', views.patient_list, name='patient_list'),
    path('pacientes/novo/', views.patient_create, name='patient_create'),
    path('pacientes/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('pacientes/<int:pk>/editar/', views.patient_edit, name='patient_edit'),
    path('pacientes/<int:pk>/excluir/', views.patient_delete, name='patient_delete'),
    
    # Odontograma
    path('pacientes/<int:patient_id>/odontograma/', views.odontogram_update, name='odontogram_update'),
    path('pacientes/<int:patient_id>/odontograma/historico/', views.odontogram_history, name='odontogram_history'),
    
    # Procedimentos
    path('procedimentos/', views.procedure_list, name='procedure_list'),
    path('procedimentos/novo/', views.procedure_create, name='procedure_create'),
    path('procedimentos/<int:pk>/editar/', views.procedure_edit, name='procedure_edit'),
    path('procedimentos/<int:pk>/excluir/', views.procedure_delete, name='procedure_delete'),
    
    # Agendamentos
    path('agendamentos/', views.appointment_list, name='appointment_list'),
    path('agendamentos/novo/', views.appointment_create, name='appointment_create'),
    path('agendamentos/<int:pk>/editar/', views.appointment_edit, name='appointment_edit'),
    path('agendamentos/<int:pk>/excluir/', views.appointment_delete, name='appointment_delete'),
    
    # Orçamentos
    path('orcamentos/', views.budget_list, name='budget_list'),
    path('orcamentos/novo/', views.budget_create, name='budget_create'),
    path('orcamentos/<int:pk>/', views.budget_detail, name='budget_detail'),
    path('orcamentos/<int:pk>/editar/', views.budget_edit, name='budget_edit'),
    path('orcamentos/<int:pk>/excluir/', views.budget_delete, name='budget_delete'),
    path('orcamentos/<int:pk>/adicionar-item/', views.budget_add_item, name='budget_add_item'),
    path('orcamentos/<int:pk>/remover-item/<int:item_id>/', views.budget_remove_item, name='budget_remove_item'),
    
    # Planos de Tratamento
    path('planos-tratamento/', views.treatment_plan_list, name='treatment_plan_list'),
    path('planos-tratamento/novo/', views.treatment_plan_create, name='treatment_plan_create'),
    path('planos-tratamento/<int:pk>/', views.treatment_plan_detail, name='treatment_plan_detail'),
    path('planos-tratamento/<int:pk>/editar/', views.treatment_plan_edit, name='treatment_plan_edit'),
    path('planos-tratamento/<int:pk>/adicionar-item/', views.treatment_plan_add_item, name='treatment_plan_add_item'),
    path('planos-tratamento/<int:pk>/atualizar-item/<int:item_id>/', views.treatment_plan_update_item, name='treatment_plan_update_item'),
    
    # Planos de Pagamento
    path('planos-pagamento/', views.payment_plan_list, name='payment_plan_list'),
    path('planos-pagamento/novo/', views.payment_plan_create, name='payment_plan_create'),
    path('planos-pagamento/<int:pk>/', views.payment_plan_detail, name='payment_plan_detail'),
    path('planos-pagamento/<int:pk>/pagar/<int:installment_id>/', views.payment_plan_pay_installment, name='payment_plan_pay_installment'),
    
    # Financeiro
    path('financeiro/', views.financial_list, name='financial_list'),
    path('financeiro/novo/', views.financial_create, name='financial_create'),
    path('financeiro/<int:pk>/editar/', views.financial_edit, name='financial_edit'),
    path('financeiro/<int:pk>/excluir/', views.financial_delete, name='financial_delete'),
    
    # Relatórios
    path('relatorios/', views.reports, name='reports'),
    path('relatorios/paciente/<int:pk>/', views.report_patient, name='report_patient'),
    
    # Perfil
    path('perfil/', views.profile, name='profile'),
]
