# Virtual Soccer Manager - Backend

Backend API desenvolvido com Django 5.2 e Django Rest Framework.

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.11+
- PostgreSQL 16
- Redis
- Docker e Docker Compose (opcional)

### Instalação Local

1. **Crie um ambiente virtual:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # ou
   venv\Scripts\activate  # Windows
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure as variáveis de ambiente:**
   ```bash
   cp .env.example .env
   # Edite o arquivo .env com suas configurações
   ```

4. **Execute as migrações:**
   ```bash
   python manage.py migrate
   ```

5. **Crie um superusuário (opcional):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Execute o servidor de desenvolvimento:**
   ```bash
   python manage.py runserver
   ```

### Executando com Docker Compose

1. **Na raiz do projeto, execute:**
   ```bash
   docker-compose up --build
   ```

2. **Execute as migrações:**
   ```bash
   docker-compose exec backend python manage.py migrate
   ```

3. **Crie um superusuário (opcional):**
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

## 📁 Estrutura do Projeto

```
backend/
├── vsm/              # Configurações do projeto Django
│   ├── settings.py   # Configurações principais
│   ├── urls.py       # URLs principais
│   ├── celery.py     # Configuração do Celery
│   └── wsgi.py       # WSGI application
├── core/             # App core (autenticação, permissões)
├── championships/    # App de campeonatos
├── participants/     # App de participantes
├── games/            # App de jogos e resultados
└── manage.py         # Script de gerenciamento Django
```

## 🔧 Configuração

### Variáveis de Ambiente

Consulte o arquivo `.env.example` para ver todas as variáveis de ambiente necessárias.

### Auth0

Para configurar a autenticação Auth0:

1. Crie uma aplicação no Auth0
2. Configure as variáveis `AUTH0_DOMAIN` e `AUTH0_AUDIENCE` no `.env`
3. Configure as roles no Auth0 (ADMIN, MODERATOR, PLAYER)

### AWS S3 (Opcional)

Para usar S3 para armazenamento de arquivos:

1. Configure `USE_S3=True` no `.env`
2. Configure as credenciais AWS
3. Configure o bucket e região

## 🧪 Testes

```bash
python manage.py test
```

## 📝 Migrações

```bash
# Criar migrações
python manage.py makemigrations

# Aplicar migrações
python manage.py migrate
```

## 🔄 Celery

Para executar o worker do Celery:

```bash
celery -A vsm worker --loglevel=info
```

Ou usando Docker Compose:

```bash
docker-compose up celery_worker
```

## 📚 API Endpoints

A API está disponível em `http://localhost:8000/api/v1/`

- `GET /api/v1/health/` - Health check
- `GET /api/v1/championships/` - Lista de campeonatos
- `POST /api/v1/championships/` - Criar campeonato
- ... (mais endpoints serão adicionados conforme a implementação)

## 🔐 Autenticação

A API usa Auth0 JWT para autenticação. Inclua o token no header:

```
Authorization: Bearer <token>
```

