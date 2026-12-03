# Gerenciador de Tarefas

API REST para criar contas, autenticar usuários e organizar tarefas. Cada usuário
só acessa as próprias tarefas. A listagem oferece busca por título ou descrição,
filtro por status e paginação.

**Stack:** Python 3.12, Django 6.0, Django REST Framework, PostgreSQL 16,
Simple JWT, Docker Compose e OpenAPI/Swagger.

## Rodar com Docker Compose

Na raiz do projeto, onde estão `manage.py` e `docker-compose.yml`:

```bash
git clone https://github.com/julianoferreiralemos/gerenciador-tarefas.git
cd gerenciador-tarefas
cp .env.example .env
docker compose up -d db
docker compose exec db pg_isready -U postgres -d tasksdb
docker compose run --rm backend python manage.py migrate
docker compose up --build backend
```

Se o PostgreSQL ainda não estiver pronto, aguarde até o `pg_isready` indicar que
está aceitando conexões antes de migrar. Os valores de exemplo são apenas para
desenvolvimento, e o arquivo `.env` não deve ser versionado.

Abra o [Swagger](http://127.0.0.1:8000/api/docs/) para consultar e experimentar a API.
O esquema OpenAPI está em [`/api/schema/`](http://127.0.0.1:8000/api/schema/).

## Rodar sem Docker

Use Python 3.12 e uma instância do PostgreSQL. Crie o banco definido em
`DB_NAME` e informe no `.env` as credenciais dessa instância. Para um banco no
mesmo computador, use `DB_HOST=127.0.0.1` em vez de `db`.

```bash
cp .env.example .env
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Ajuste o `.env` antes de executar as migrações. No PowerShell, ative o
ambiente virtual com `.venv\Scripts\Activate.ps1`.

## Endpoints principais

| Método | Caminho | Uso |
| --- | --- | --- |
| POST | `/api/auth/register/` | Criar conta |
| POST | `/api/auth/login/` | Obter tokens JWT de acesso e atualização |
| POST | `/api/auth/refresh/` | Atualizar o token de acesso |
| GET | `/api/auth/me/` | Consultar a conta autenticada |
| GET, POST | `/api/tasks/` | Listar ou criar tarefas |
| GET, PATCH, PUT, DELETE | `/api/tasks/{id}/` | Consultar, atualizar ou excluir uma tarefa |

Envie `Authorization: Bearer <access_token>` para acessar as rotas protegidas.
Exemplo de filtro: `GET /api/tasks/?completed=false&search=estudar`.

## Testes

```bash
python manage.py test
# Ou com Docker Compose, após iniciar o banco:
docker compose run --rm backend python manage.py test
```

O usuário de banco configurado precisa poder criar o banco temporário de
testes. O GitHub Actions executa a suíte com PostgreSQL em pull requests e
pushes na branch `main`.

## Estrutura

- `apps/tasks/`: modelo, filtros e API de tarefas.
- `apps/core/`: views e serializers usados por cadastro e perfil.
- `apps/accounts/`: testes da API de autenticação.
- `config/`: configurações do Django e rotas do projeto.
