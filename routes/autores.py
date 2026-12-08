# Nome: Ana Helena Viana Buery Silva
# ==========================================
# BLUEPRINT DE AUTORES
# ==========================================
import sqlite3

from flask import Blueprint, request, jsonify

from database import conectar_banco
from routes.auth import administrador_obrigatorio

autores_bp = Blueprint("autores", __name__)


# ==========================================
# VALIDAÇÃO
# ==========================================
# Retorna (nome, nacionalidade, erro). Se houver erro, os dois primeiros são None.
def validar_autor(dados):
    if not isinstance(dados, dict):
        return None, None, "Envie os dados em formato JSON."

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not isinstance(nome, str) or not nome.strip():
        return None, None, "O campo nome é obrigatório."

    if nacionalidade is not None:
        if not isinstance(nacionalidade, str):
            return None, None, "O campo nacionalidade deve ser um texto."
        nacionalidade = nacionalidade.strip() or None

    return nome.strip(), nacionalidade, None


def buscar_autor(conexao, id):
    return conexao.execute(
        "SELECT * FROM autores WHERE id = ?", (id,)
    ).fetchone()


# ==========================================
# GET /autores - LISTAR TODOS OS AUTORES
# ==========================================
@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar_banco()
    try:
        autores = conexao.execute(
            "SELECT * FROM autores ORDER BY nome"
        ).fetchall()
    finally:
        conexao.close()

    return jsonify([dict(autor) for autor in autores]), 200


# ==========================================
# GET /autores/<id> - CONSULTAR AUTOR
# ==========================================
@autores_bp.route("/autores/<int:id>", methods=["GET"])
def consultar_autor(id):
    conexao = conectar_banco()
    try:
        autor = buscar_autor(conexao, id)
    finally:
        conexao.close()

    if autor is None:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify(dict(autor)), 200


# ==========================================
# POST /autores - CADASTRAR AUTOR (administrador)
# ==========================================
@autores_bp.route("/autores", methods=["POST"])
@administrador_obrigatorio
def cadastrar_autor():
    nome, nacionalidade, erro = validar_autor(request.get_json(silent=True))

    if erro:
        return jsonify({"erro": erro}), 400

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (nome, nacionalidade),
        )
        conexao.commit()
        id_autor = cursor.lastrowid
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Autor cadastrado com sucesso!",
        "autor": {"id": id_autor, "nome": nome, "nacionalidade": nacionalidade},
    }), 201


# ==========================================
# PUT /autores/<id> - ATUALIZAR AUTOR (administrador)
# ==========================================
@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@administrador_obrigatorio
def atualizar_autor(id):
    nome, nacionalidade, erro = validar_autor(request.get_json(silent=True))

    if erro:
        return jsonify({"erro": erro}), 400

    conexao = conectar_banco()
    try:
        # Verifica se o autor existe antes de atualizar
        if buscar_autor(conexao, id) is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, id),
        )
        conexao.commit()
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Autor atualizado com sucesso!",
        "autor": {"id": id, "nome": nome, "nacionalidade": nacionalidade},
    }), 200


# ==========================================
# DELETE /autores/<id> - EXCLUIR AUTOR (administrador)
# ==========================================
@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@administrador_obrigatorio
def excluir_autor(id):
    conexao = conectar_banco()
    try:
        # Verifica se o autor existe antes de excluir
        if buscar_autor(conexao, id) is None:
            return jsonify({"erro": "Autor não encontrado."}), 404

        try:
            conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
            conexao.commit()
        except sqlite3.IntegrityError:
            # Ainda existem livros ligados a este autor
            return jsonify({
                "erro": "Não é possível excluir: o autor possui livros cadastrados."
            }), 409
    finally:
        conexao.close()

    return jsonify({"mensagem": "Autor excluído com sucesso!"}), 200