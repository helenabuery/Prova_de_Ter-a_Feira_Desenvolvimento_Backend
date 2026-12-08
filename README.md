<!-- Nome: Ana Helena Viana Buery Silva -->
# API REST - Biblioteca

API REST para gerenciamento de uma biblioteca, desenvolvida com **Python, Flask e SQLite**,
com módulos separados em **Blueprints** e autenticação via **JWT**.

**Nome:** Ana Helena Viana Buery Silva

## Estrutura

```
biblioteca_api/
├── app.py            # criação do app, JWT, tratamento de erros, registro dos Blueprints
├── database.py       # conexão com SQLite e criação das tabelas
├── biblioteca.db     # banco de dados SQLite
├── requirements.txt
├── README.md
└── routes/
    ├── __init__.py
    ├── autores.py    # CRUD de autores
    ├── livros.py     # CRUD de livros (JOIN com autores)
    └── auth.py       # cadastro, login, perfil e controle de acesso por perfil
```

## Como executar

```bash
python -m venv venv
venv\Scripts\activate          # Windows   |   source venv/bin/activate  (Linux/Mac)
pip install -r requirements.txt
python database.py             # cria/atualiza as tabelas
python app.py                  # sobe a API em http://127.0.0.1:5000
```

**Administrador padrão** (criado em `database.py`):
`admin@biblioteca.com` / `admin123`

> O `/cadastro` sempre cria usuários com perfil `usuario`. Isso evita que alguém se
> promova a administrador por conta própria. Em produção, defina `JWT_SECRET_KEY`,
> `ADMIN_EMAIL` e `ADMIN_SENHA` como variáveis de ambiente.

## Banco de dados

| Tabela | Campos |
|---|---|
| autores | id (PK), nome (NOT NULL), nacionalidade |
| livros | id (PK), titulo (NOT NULL), ano, autor_id (FK → autores.id) |
| usuarios | id (PK), nome (NOT NULL), email (UNIQUE), senha (hash), perfil (`usuario` ou `administrador`) |

## Endpoints e permissões

| Método | Endpoint | Acesso | Sucesso |
|---|---|---|---|
| POST | /cadastro | público | 201 |
| POST | /login | público | 200 (retorna o JWT) |
| GET | /perfil | token válido | 200 |
| GET | /autores, /autores/<id> | público | 200 |
| POST | /autores | administrador | 201 |
| PUT | /autores/<id> | administrador | 200 |
| DELETE | /autores/<id> | administrador | 200 |
| GET | /livros, /livros/<id> | público (traz o autor via JOIN) | 200 |
| POST | /livros | administrador | 201 |
| PUT | /livros/<id> | administrador | 200 |
| DELETE | /livros/<id> | administrador | 200 |

Rotas protegidas exigem o cabeçalho `Authorization: Bearer <token>`.

## Códigos HTTP e padrão de resposta

- Sucesso: `{"mensagem": "...", ...dados}` (listas e consultas retornam os dados diretamente)
- Erro: `{"erro": "descrição do problema"}`

| Código | Quando |
|---|---|
| 200 / 201 | Sucesso / criado |
| 400 | JSON ausente, campo obrigatório faltando ou inválido, autor inexistente ao cadastrar livro |
| 401 | Sem token, token inválido/expirado ou login incorreto |
| 403 | Autenticado, mas sem perfil de administrador |
| 404 | Registro ou rota inexistente |
| 405 | Método não permitido |
| 409 | E-mail já cadastrado; excluir autor que ainda possui livros |
| 500 | Erro interno |

## Testes (Postman)

Importe `biblioteca_api.postman_collection.json` no Postman e execute a coleção
(Collection Runner) com a API rodando. As 16 requisições estão numeradas conforme o
enunciado e cada uma valida o código HTTP esperado. O token é salvo automaticamente
nas variáveis da coleção.