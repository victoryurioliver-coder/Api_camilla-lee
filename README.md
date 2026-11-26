
# API Camila Lee

Olá! Este é um projeto que estou desenvolvendo como parte da minha evolução nos estudos de desenvolvimento backend.

A ideia é construir uma API utilizando Python, Django e Django REST Framework, colocando em prática os conhecimentos que venho adquirindo sobre criação de sistemas, organização de código, comunicação entre aplicações e gerenciamento de dados.

## Sobre o projeto

A API foi criada para trabalhar com o gerenciamento de mensagens e depoimentos. Durante o desenvolvimento, estou implementando funcionalidades que permitem cadastrar, consultar, atualizar e excluir informações.

Mais do que desenvolver as funcionalidades, o objetivo é entender como cada parte de uma API funciona e como organizar um projeto de forma clara e eficiente.

## Tecnologias utilizadas

- Python
- Django
- Django REST Framework
- SQLite
- Git e GitHub

## O que já foi desenvolvido

- Criação da estrutura inicial da API.
- Modelos para armazenamento de informações.
- Serialização e validação de dados.
- Operações CRUD para mensagens e depoimentos.
- Autenticação utilizando token.
- Controle de permissões de acesso.
- Paginação de resultados.
- Pesquisa e ordenação de registros.

## Principais rotas

### Mensagens

| Método | Rota | Funcionalidade |
|---|---|---|
| GET | `/api/mensagem/` | Consultar mensagens |
| POST | `/api/mensagem/` | Cadastrar mensagem |
| GET | `/api/mensagem/<id>/` | Consultar uma mensagem |
| PUT | `/api/mensagem/<id>/` | Atualizar mensagem |
| PATCH | `/api/mensagem/<id>/` | Atualizar parcialmente |
| DELETE | `/api/mensagem/<id>/` | Excluir mensagem |

### Autenticação

| Método | Rota | Funcionalidade |
|---|---|---|
| POST | `/api/token/` | Gerar token de acesso |

## Como executar o projeto

Primeiro, clone o repositório:

```bash
git clone https://github.com/victoryurioliver-coder/Api_camila-lee.git
```

Entre na pasta do projeto:

```bash
cd Api_camila_lee
```

Crie o ambiente virtual:

```bash
python -m venv venv
```

Ative o ambiente virtual:

```powershell
.\venv\Scripts\Activate.ps1
```

Instale as dependências:

```bash
pip install django djangorestframework
```

Execute as migrações:

```bash
python manage.py migrate
```

Inicie o servidor:

```bash
python manage.py runserver
```

Depois disso, a API estará disponível em:

`http://127.0.0.1:8000/`

## Próximas etapas

O projeto continua em desenvolvimento. As próximas etapas envolvem ampliar os testes, melhorar a documentação, revisar as funcionalidades existentes e avançar na estrutura da aplicação.

## Considerações finais

Este projeto representa uma etapa importante do meu aprendizado. Cada funcionalidade implementada tem contribuído para entender melhor como funciona o desenvolvimento de APIs e como transformar conceitos estudados em soluções práticas.

