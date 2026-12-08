# Nome: SEU NOME COMPLETO
# ==========================================
# BANCO DE DADOS - SQLite
# ==========================================
import os
import sqlite3
from werkzeug.security import generate_password_hash

# Caminho absoluto: o banco é sempre criado na pasta do projeto,
# não importa de onde o servidor seja iniciado.
PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
NOME_BANCO = os.environ.get(
    "BIBLIOTECA_DB", os.path.join(PASTA_PROJETO, "biblioteca.db")
)


# ==========================================
# CONEXÃO COM O BANCO DE DADOS
# ==========================================
def conectar_banco():
    conexao = sqlite3.connect(NOME_BANCO)
    conexao.row_factory = sqlite3.Row
    # O SQLite não verifica chaves estrangeiras por padrão
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


# ==========================================
# CRIAÇÃO DAS TABELAS
# ==========================================
def criar_tabelas():
    conexao = conectar_banco()
    try:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS autores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                nacionalidade TEXT
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                ano INTEGER,
                autor_id INTEGER NOT NULL,
                FOREIGN KEY (autor_id) REFERENCES autores (id)
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha TEXT NOT NULL,
                perfil TEXT NOT NULL DEFAULT 'usuario'
                    CHECK (perfil IN ('usuario', 'administrador'))
            )
        """)
        conexao.commit()

        criar_administrador_padrao(conexao)
    finally:
        conexao.close()


# ==========================================
# ADMINISTRADOR PADRÃO
# ==========================================
# O /cadastro cria apenas usuários comuns (um usuário não pode se
# promover sozinho a administrador). Por isso, o primeiro administrador
# é criado aqui, na inicialização do banco.
def criar_administrador_padrao(conexao):
    email = os.environ.get("ADMIN_EMAIL", "admin@biblioteca.com")
    senha = os.environ.get("ADMIN_SENHA", "admin123")

    existe = conexao.execute(
        "SELECT id FROM usuarios WHERE email = ?", (email,)
    ).fetchone()

    if existe is None:
        conexao.execute(
            """
            INSERT INTO usuarios (nome, email, senha, perfil)
            VALUES (?, ?, ?, 'administrador')
            """,
            ("Administrador", email, generate_password_hash(senha)),
        )
        conexao.commit()


if __name__ == "__main__":
    criar_tabelas()
    print("Banco de dados criado/atualizado com sucesso!")