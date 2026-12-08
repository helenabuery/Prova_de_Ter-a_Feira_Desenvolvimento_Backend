# Nome: Ana Helena Viana Buery Silva

import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from werkzeug.exceptions import HTTPException

from database import criar_tabelas
from routes.auth import auth_bp
from routes.autores import autores_bp
from routes.livros import livros_bp

app = Flask(__name__)
app.json.ensure_ascii = False  # mantém acentos legíveis no JSON

# ==========================================
# CONFIGURAÇÃO DO JWT
# ==========================================
# Em produção, use uma chave forte em variável de ambiente
# e nunca publique a chave no GitHub.
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "chave-secreta-desenvolvimento-biblioteca-api-2026"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # 1 hora

jwt = JWTManager(app)


# ==========================================
# RESPOSTAS PADRONIZADAS PARA ERROS DE JWT
# ==========================================
@jwt.unauthorized_loader
def token_ausente(motivo):
    return jsonify({
        "erro": "Token de acesso não informado. Use o cabeçalho Authorization: Bearer <token>."
    }), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({"erro": "Token inválido."}), 401


@jwt.expired_token_loader
def token_expirado(cabecalho, dados):
    return jsonify({"erro": "Token expirado. Faça login novamente."}), 401


# ==========================================
# TRATAMENTO GLOBAL DE ERROS (sempre em JSON)
# ==========================================
@app.errorhandler(HTTPException)
def erro_http(erro):
    mensagens = {
        400: "Requisição inválida.",
        404: "Recurso não encontrado.",
        405: "Método não permitido para este endpoint.",
        415: "Envie os dados em formato JSON (Content-Type: application/json).",
    }
    mensagem = mensagens.get(erro.code, erro.description)
    return jsonify({"erro": mensagem}), erro.code


@app.errorhandler(Exception)
def erro_interno(erro):
    app.logger.exception(erro)
    return jsonify({"erro": "Erro interno do servidor."}), 500


# ==========================================
# BLUEPRINTS
# ==========================================
app.register_blueprint(auth_bp)
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)


# ==========================================
# ROTA INICIAL
# ==========================================
@app.route("/", methods=["GET"])
def inicio():
    return jsonify({"mensagem": "API da Biblioteca", "versao": "2.0"}), 200


# Garante que as tabelas existam ao iniciar a aplicação
criar_tabelas()

if __name__ == "__main__":
    app.run(debug=True)