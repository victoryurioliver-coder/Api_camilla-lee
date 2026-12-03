# API Camila Lee

API REST em **Python / Django REST Framework** para o site da Camila Lee: usuários e perfis, login com JWT, mensagens de contato, depoimentos, recuperação de senha e histórico de logins (para o painel admin).

- **Documentação interativa (Swagger):** `/api/docs/` · ReDoc: `/api/redoc/` · Esquema: `/api/schema/` (cópia em `docs/openapi.yaml`)

## Tecnologias
Django 5.2 · Django REST Framework · Simple JWT · drf-spectacular · django-cors-headers · WhiteNoise + gunicorn · SQLite (local) / PostgreSQL (produção)

## Como executar (local)
```bash
python -m venv venv
source venv/bin/activate          # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env              # Windows: Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser  # já cria com perfil ADMIN
python manage.py runserver
```
Abra http://127.0.0.1:8000/api/docs/. Em `DEBUG=True` o e-mail de recuperação de senha (código de 6 dígitos) aparece no terminal.

## Autenticação
1. `POST /api/auth/cadastro/` → 201
2. `POST /api/auth/login/` com `{"email","senha"}` → `access` + `refresh`
3. Envie `Authorization: Bearer <access>` nas rotas protegidas (o access vale 30 min)
4. `POST /api/auth/refresh/` com o `refresh` renova o access

## Endpoints
Acesso: 🌐 público · 🔑 autenticado · 🛡️ só ADMIN

| Método | Rota | Descrição | Acesso |
|---|---|---|---|
| POST | `/api/auth/cadastro/` | Cadastrar usuário | 🌐 |
| POST | `/api/auth/login/` | Login (registra no histórico) | 🌐 |
| POST | `/api/auth/refresh/` | Renovar token | 🌐 |
| POST | `/api/auth/logout/` | Invalidar o refresh token | 🔑 |
| POST | `/api/auth/esqueci-senha/` | Enviar código de 6 dígitos por e-mail | 🌐 |
| POST | `/api/auth/redefinir-senha/` | Trocar a senha com o código | 🌐 |
| GET/PUT/PATCH/DELETE | `/api/usuarios/me/` | Ver, editar e excluir a própria conta | 🔑 |
| GET/POST | `/api/mensagem/` | Listar (só as suas; ADMIN vê todas) · enviar | 🔑 |
| GET/PUT/PATCH/DELETE | `/api/mensagem/{id}/` | Dono ou ADMIN | 🔑 |
| GET | `/api/depoimentos/` e `/{id}/` | Listar e consultar | 🌐 |
| POST/PUT/PATCH/DELETE | `/api/depoimentos/[{id}/]` | Gerenciar | 🛡️ |
| GET | `/api/admin/usuarios/` | Listar usuários (`search`, `perfil`, `is_active`, `ordering`) | 🛡️ |
| GET/PUT/PATCH/DELETE | `/api/admin/usuarios/{id}/` | Alterar perfil/situação, excluir | 🛡️ |
| GET | `/api/admin/logins/` | Histórico de logins (`status`, `search`, `data_inicio`, `data_fim`) | 🛡️ |
| GET | `/api/admin/logins/resumo/` | Indicadores de acesso (`dias`, padrão 30) | 🛡️ |
| GET | `/api/saude/` | Health check | 🌐 |

Listagens aceitam `?page=`, `?page_size=` (máx. 100), `?search=` e `?ordering=campo` (ou `-campo`).
Serviços das mensagens: `NOIVAS`, `AUDIOVISUAL`, `CORTE_CABELO`, `CARACTERIZACAO`, `OUTROS`.

## Erros
Todo erro usa o mesmo formato:
```json
{ "status": 400, "erro": "Requisição inválida", "mensagem": "Os dados enviados são inválidos.", "detalhes": { "email": ["..."] } }
```
400 validação · 401 sem token/login errado · 403 sem permissão · 404 não encontrado · 429 limite de requisições (login, cadastro, recuperação de senha).

## Testes
```bash
python manage.py test      # 28 testes automatizados
```

## Publicação (Render)
1. Suba o projeto no GitHub e crie um **Blueprint** no Render apontando para o repositório (usa `render.yaml`).
2. Defina `CORS_ALLOWED_ORIGINS` (URL do seu front), `ADMIN_EMAIL` e `ADMIN_SENHA` (o `build.sh` cria o administrador).
3. Acesse `https://SUA-API.onrender.com/api/docs/`.
