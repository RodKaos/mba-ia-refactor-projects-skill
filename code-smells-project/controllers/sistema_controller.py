from flask import jsonify, request

from config.settings import DEBUG
from models import sistema_model


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


def health_check():
    counts = sistema_model.health_counts()
    return jsonify({
        "status": "ok",
        "database": "connected",
        "counts": counts,
        "versao": "1.0.0",
        "ambiente": "producao",
        "debug": DEBUG,
    }), 200


def reset_database():
    sistema_model.reset_database()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def executar_query():
    dados = request.get_json() or {}
    query = dados.get("sql", "")
    if not query:
        return jsonify({"erro": "Query não informada"}), 400

    normalizada = query.strip().rstrip(";")
    if not normalizada.upper().startswith("SELECT") or ";" in normalizada:
        return jsonify({
            "erro": "Apenas consultas SELECT são permitidas",
            "sucesso": False,
        }), 403

    try:
        rows = sistema_model.executar_select(normalizada)
        return jsonify({"dados": rows, "sucesso": True}), 200
    except Exception as error:
        return jsonify({"erro": str(error)}), 500
