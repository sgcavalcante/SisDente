# Manual de Instalação - SisDente (Django)

## Sistema de Gestão Odontológica

Este manual contém todas as instruções necessárias para instalar e executar o SisDente na sua máquina local.

---

## Requisitos do Sistema

Antes de iniciar a instalação, certifique-se de que sua máquina possui os seguintes requisitos:

| Requisito | Versão Mínima | Recomendado |
|-----------|---------------|-------------|
| Python | 3.10 | 3.11+ |
| pip | 21.0 | Última versão |
| SQLite | 3.x | Incluído no Python |
| Sistema Operacional | Windows 10, macOS 10.15, Ubuntu 20.04 | Qualquer versão recente |

---

## Passo 1: Instalar Python

### Windows

1. Acesse [python.org/downloads](https://www.python.org/downloads/)
2. Baixe a versão mais recente do Python 3.11+
3. Execute o instalador e **marque a opção "Add Python to PATH"**
4. Clique em "Install Now"

### macOS

```bash
# Usando Homebrew
brew install python@3.11
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

---

## Passo 2: Baixar o Projeto

### Opção A: Download do ZIP

1. Baixe o arquivo ZIP do projeto
2. Extraia para uma pasta de sua preferência (ex: `C:\Projetos\sisdente-django` ou `~/projetos/sisdente-django`)

### Opção B: Git Clone (se disponível)

```bash
git clone <url-do-repositorio> sisdente-django
cd sisdente-django
```

---

## Passo 3: Criar Ambiente Virtual

É altamente recomendado usar um ambiente virtual para isolar as dependências do projeto.

### Windows

```bash
cd sisdente-django
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
cd sisdente-django
python3 -m venv venv
source venv/bin/activate
```

> **Nota:** Você saberá que o ambiente virtual está ativo quando ver `(venv)` no início da linha de comando.

---

## Passo 4: Instalar Dependências

Com o ambiente virtual ativo, instale as dependências do projeto:

```bash
pip install --upgrade pip
pip install django
pip install pillow  # Para upload de imagens (opcional)
```

---

## Passo 5: Configurar o Banco de Dados

O SisDente usa SQLite por padrão, que não requer instalação adicional. Para configurar o banco de dados:

```bash
python manage.py makemigrations core
python manage.py migrate
```

### Usando MySQL ou PostgreSQL (Opcional)

Se preferir usar MySQL ou PostgreSQL, edite o arquivo `sisdente/settings.py`:

**Para MySQL:**

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'sisdente_db',
        'USER': 'seu_usuario',
        'PASSWORD': 'sua_senha',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

Instale o driver:
```bash
pip install mysqlclient
# ou
pip install pymysql
```

**Para PostgreSQL:**

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'sisdente_db',
        'USER': 'seu_usuario',
        'PASSWORD': 'sua_senha',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

Instale o driver:
```bash
pip install psycopg2-binary
```

---

## Passo 6: Criar Superusuário (Opcional)

Para acessar o painel administrativo do Django:

```bash
python manage.py createsuperuser
```

Siga as instruções para criar um usuário administrador.

---

## Passo 7: Executar o Servidor

Inicie o servidor de desenvolvimento:

```bash
python manage.py runserver
```

O sistema estará disponível em: **http://127.0.0.1:8000/**

Para acessar de outros dispositivos na rede local:

```bash
python manage.py runserver 0.0.0.0:8000
```

---

## Passo 8: Acessar o Sistema

1. Abra o navegador e acesse **http://127.0.0.1:8000/**
2. Clique em **"Criar Conta Gratuita"** para se cadastrar como odontologista
3. Preencha seus dados (nome, email, CRO, senha)
4. Após o cadastro, você será redirecionado para o Dashboard

---

## Estrutura do Projeto

```
sisdente-django/
├── core/                    # App principal
│   ├── migrations/          # Migrações do banco de dados
│   ├── models.py           # Modelos (tabelas)
│   ├── views.py            # Views (lógica)
│   ├── forms.py            # Formulários
│   ├── urls.py             # URLs do app
│   └── admin.py            # Configuração do admin
├── sisdente/               # Configurações do projeto
│   ├── settings.py         # Configurações gerais
│   ├── urls.py             # URLs principais
│   └── wsgi.py             # Configuração WSGI
├── templates/              # Templates HTML
│   ├── base.html           # Template base
│   ├── home.html           # Página inicial
│   ├── base_dashboard.html # Base do dashboard
│   ├── dashboard/          # Templates do dashboard
│   ├── patients/           # Templates de pacientes
│   ├── appointments/       # Templates de agendamentos
│   ├── budgets/            # Templates de orçamentos
│   ├── treatment_plans/    # Templates de planos de tratamento
│   ├── payment_plans/      # Templates de planos de pagamento
│   ├── financial/          # Templates financeiros
│   ├── reports/            # Templates de relatórios
│   ├── profile/            # Templates de perfil
│   └── registration/       # Templates de autenticação
├── static/                 # Arquivos estáticos
│   └── css/
│       └── style.css       # Estilos customizados
├── manage.py               # Script de gerenciamento
└── requirements.txt        # Dependências (se existir)
```

---

## Funcionalidades do Sistema

### 1. Gestão de Pacientes
- Cadastro completo com dados pessoais e médicos
- Histórico de consultas e tratamentos
- Odontograma interativo

### 2. Agendamentos
- Criação e edição de agendamentos
- Filtros por data e status
- Vinculação com procedimentos

### 3. Orçamentos
- Criação de orçamentos detalhados
- Adição de múltiplos procedimentos
- Controle de status (rascunho, enviado, aprovado, rejeitado)

### 4. Planos de Tratamento
- Organização de procedimentos em etapas
- Acompanhamento de status por etapa
- Vinculação com paciente

### 5. Planos de Pagamento
- Parcelamento de valores
- Controle de parcelas e vencimentos
- Registro de pagamentos

### 6. Gestão Financeira
- Registro de receitas e despesas
- Dashboard com resumo mensal
- Filtros por tipo e período

### 7. Relatórios
- Relatório completo por paciente
- Histórico de agendamentos, orçamentos e tratamentos
- Opção de impressão

### 8. Odontograma Interativo
- Visualização das arcadas superior e inferior
- 12 status diferentes para cada dente
- Registro de faces afetadas
- Histórico de alterações

---

## Configurações Adicionais

### Configurar Email (Recuperação de Senha)

Edite `sisdente/settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'  # ou seu servidor SMTP
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'seu_email@gmail.com'
EMAIL_HOST_PASSWORD = 'sua_senha_de_app'
DEFAULT_FROM_EMAIL = 'SisDente <seu_email@gmail.com>'
```

> **Nota:** Para Gmail, use uma "Senha de App" em vez da senha normal.

### Modo de Produção

Para usar em produção, altere em `sisdente/settings.py`:

```python
DEBUG = False
ALLOWED_HOSTS = ['seu-dominio.com', 'www.seu-dominio.com']
```

E configure um servidor web como Nginx + Gunicorn:

```bash
pip install gunicorn
gunicorn sisdente.wsgi:application --bind 0.0.0.0:8000
```

---

## Solução de Problemas

### Erro: "No module named 'django'"

Certifique-se de que o ambiente virtual está ativo:
```bash
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
```

### Erro: "Port already in use"

Outra aplicação está usando a porta 8000. Use outra porta:
```bash
python manage.py runserver 8080
```

### Erro: "CSRF verification failed"

Limpe os cookies do navegador ou adicione o domínio em `CSRF_TRUSTED_ORIGINS` no settings.py.

### Erro nas migrações

Tente recriar as migrações:
```bash
python manage.py makemigrations core --empty
python manage.py migrate --fake
python manage.py makemigrations core
python manage.py migrate
```

---

## Backup do Banco de Dados

### SQLite

Simplesmente copie o arquivo `db.sqlite3`:
```bash
cp db.sqlite3 backup_db.sqlite3
```

### MySQL/PostgreSQL

Use as ferramentas nativas:
```bash
# MySQL
mysqldump -u usuario -p sisdente_db > backup.sql

# PostgreSQL
pg_dump -U usuario sisdente_db > backup.sql
```

---

## Suporte

Para dúvidas ou problemas, consulte a documentação oficial do Django em [docs.djangoproject.com](https://docs.djangoproject.com/).

---

**Desenvolvido com Django 5.x e Python 3.11+**

*SisDente - Sistema de Gestão Odontológica*
