# Nome: Ana Helena Viana Buery Silva
# ==========================================
# BLUEPRINT DE AUTENTICAÇÃO (JWT)
# ==========================================
import sqlite3
from functools import wraps

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    get_jwt_identity,
    jwt_required,
    verify_jwt_in_request,
)
from werkzeug.security import check_password_hash, generate_password_hash

from database import conectar_banco

auth_bp = Blueprint("auth", __name__)


# ==========================================
# AUTORIZAÇÃO POR PERFIL
# ==========================================
# Decorator usado nas rotas que só o administrador pode acessar.
# 401 -> sem token / token inválido (tratado pelo JWTManager no app.py)
# 403 -> autenticado, mas sem permissão
def administrador_obrigatorio(funcao):
    @wraps(funcao)
    def verificar(*args, **kwargs):
        verify_jwt_in_request()
        usuario_id = get_jwt_identity()

        conexao = conectar_banco()
        try:
            usuario = conexao.execute(
                "SELECT perfil FROM usuarios WHERE id = ?", (usuario_id,)
            ).fetchone()
        finally:
            conexao.close()

        if usuario is None:
            return jsonify({"erro": "Usuário do token não existe mais."}), 401

        if usuario["perfil"] != "administrador":
            return jsonify({
                "erro": "Acesso negado. Apenas administradores podem realizar esta operação."
            }), 403

        return funcao(*args, **kwargs)

    return verificar


# ==========================================
# POST /cadastro - CADASTRAR USUÁRIO
# ==========================================
@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    nome = str(dados.get("nome") or "").strip()
    email = str(dados.get("email") or "").strip().lower()
    senha = dados.get("senha")

    if not nome or not email or not senha:
        return jsonify({
            "erro": "Os campos nome, email e senha são obrigatórios."
        }), 400

    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"erro": "E-mail inválido."}), 400

    if not isinstance(senha, str) or len(senha) < 6:
        return jsonify({"erro": "A senha deve ter pelo menos 6 caracteres."}), 400

    # Nunca armazenamos a senha original, apenas o hash
    senha_hash = generate_password_hash(senha)

    conexao = conectar_banco()
    try:
        # O perfil NÃO vem do cliente: todo cadastro público é "usuario"
        cursor = conexao.execute(
            """
            INSERT INTO usuarios (nome, email, senha, perfil)
            VALUES (?, ?, ?, 'usuario')
            """,
            (nome, email, senha_hash),
        )
        conexao.commit()
        id_usuario = cursor.lastrowid
    except sqlite3.IntegrityError:
        return jsonify({"erro": "Já existe um usuário com este e-mail."}), 409
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Usuário cadastrado com sucesso!",
        "usuario": {
            "id": id_usuario,
            "nome": nome,
            "email": email,
            "perfil": "usuario",
        },
    }), 201


# ==========================================
# POST /login - REALIZAR LOGIN
# ==========================================
@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    email = str(dados.get("email") or "").strip().lower()
    senha = dados.get("senha")

    if not email or not senha or not isinstance(senha, str):
        return jsonify({"erro": "Informe e-mail e senha."}), 400

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT * FROM usuarios WHERE email = ?", (email,)
        ).fetchone()
    finally:
        conexao.close()

    # Mesma mensagem nos dois casos para não revelar se o e-mail existe
    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "Usuário ou senha inválidos."}), 401

    token = create_access_token(identity=str(usuario["id"]))

    return jsonify({
        "mensagem": "Login realizado com sucesso!",
        "token": token,
        "tipo": "Bearer",
    }), 200


# ==========================================
# GET /perfil - CONSULTAR PERFIL AUTENTICADO
# ==========================================
@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    usuario_id = get_jwt_identity()

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
            (usuario_id,),
        ).fetchone()
    finally:
        conexao.close()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify({
        "mensagem": "Acesso autorizado!",
        "usuario": dict(usuario),
    }), 200