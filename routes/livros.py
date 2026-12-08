# Nome: Ana Helena Viana Buery Silva
# ==========================================
# BLUEPRINT DE LIVROS
# ==========================================
from flask import Blueprint, request, jsonify

from database import conectar_banco
from routes.auth import administrador_obrigatorio

livros_bp = Blueprint("livros", __name__)

# Consulta base com JOIN: traz o livro junto com os dados do autor
SQL_LIVROS_COM_AUTOR = """
    SELECT
        livros.id,
        livros.titulo,
        livros.ano,
        livros.autor_id,
        autores.nome AS autor_nome,
        autores.nacionalidade AS autor_nacionalidade
    FROM livros
    INNER JOIN autores ON livros.autor_id = autores.id
"""


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================
def formatar_livro(linha):
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor_nome"],
            "nacionalidade": linha["autor_nacionalidade"],
        },
    }


def buscar_livro(conexao, id):
    return conexao.execute(
        SQL_LIVROS_COM_AUTOR + " WHERE livros.id = ?", (id,)
    ).fetchone()


def e_inteiro(valor):
    # bool é subclasse de int em Python, então precisa ser excluído
    return isinstance(valor, int) and not isinstance(valor, bool)


# Retorna (titulo, ano, autor_id, erro)
def validar_livro(dados, conexao):
    if not isinstance(dados, dict):
        return None, None, None, "Envie os dados em formato JSON."

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not isinstance(titulo, str) or not titulo.strip():
        return None, None, None, "O campo titulo é obrigatório."

    if autor_id is None:
        return None, None, None, "O campo autor_id é obrigatório."

    if not e_inteiro(autor_id):
        return None, None, None, "O campo autor_id deve ser um número inteiro."

    if ano is not None and not e_inteiro(ano):
        return None, None, None, "O campo ano deve ser um número inteiro."

    # Todo livro precisa estar relacionado a um autor existente
    autor = conexao.execute(
        "SELECT id FROM autores WHERE id = ?", (autor_id,)
    ).fetchone()
    if autor is None:
        return None, None, None, "O autor informado não existe."

    return titulo.strip(), ano, autor_id, None


# ==========================================
# GET /livros - LISTAR LIVROS (com dados do autor)
# ==========================================
@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conexao = conectar_banco()
    try:
        livros = conexao.execute(
            SQL_LIVROS_COM_AUTOR + " ORDER BY livros.titulo"
        ).fetchall()
    finally:
        conexao.close()

    return jsonify([formatar_livro(livro) for livro in livros]), 200


# ==========================================
# GET /livros/<id> - CONSULTAR LIVRO (com dados do autor)
# ==========================================
@livros_bp.route("/livros/<int:id>", methods=["GET"])
def consultar_livro(id):
    conexao = conectar_banco()
    try:
        livro = buscar_livro(conexao, id)
    finally:
        conexao.close()

    if livro is None:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify(formatar_livro(livro)), 200


# ==========================================
# POST /livros - CADASTRAR LIVRO (administrador)
# ==========================================
@livros_bp.route("/livros", methods=["POST"])
@administrador_obrigatorio
def cadastrar_livro():
    conexao = conectar_banco()
    try:
        titulo, ano, autor_id, erro = validar_livro(
            request.get_json(silent=True), conexao
        )
        if erro:
            return jsonify({"erro": erro}), 400

        cursor = conexao.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
            (titulo, ano, autor_id),
        )
        conexao.commit()
        livro = buscar_livro(conexao, cursor.lastrowid)
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Livro cadastrado com sucesso!",
        "livro": formatar_livro(livro),
    }), 201


# ==========================================
# PUT /livros/<id> - ATUALIZAR LIVRO (administrador)
# ==========================================
@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@administrador_obrigatorio
def atualizar_livro(id):
    conexao = conectar_banco()
    try:
        # Verifica se o livro existe antes de atualizar
        if buscar_livro(conexao, id) is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        titulo, ano, autor_id, erro = validar_livro(
            request.get_json(silent=True), conexao
        )
        if erro:
            return jsonify({"erro": erro}), 400

        conexao.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
            (titulo, ano, autor_id, id),
        )
        conexao.commit()
        livro = buscar_livro(conexao, id)
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Livro atualizado com sucesso!",
        "livro": formatar_livro(livro),
    }), 200


# ==========================================
# DELETE /livros/<id> - EXCLUIR LIVRO (administrador)
# ==========================================
@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@administrador_obrigatorio
def excluir_livro(id):
    conexao = conectar_banco()
    try:
        # Verifica se o livro existe antes de excluir
        if buscar_livro(conexao, id) is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
        conexao.commit()
    finally:
        conexao.close()

    return jsonify({"mensagem": "Livro excluído com sucesso!"}), 200