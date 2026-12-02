from collections import defaultdict
import os
import time

import bcrypt
from dotenv import load_dotenv
from flask import Flask, jsonify, request
import pymysql

load_dotenv()

app = Flask(__name__)

# Hash dummy pré-gerado para mitigar timing side-channel quando o usuário não existe
_DUMMY_HASH = bcrypt.hashpw(b"dummy-timing-guard", bcrypt.gensalt())

# Rate limit simples em memória para /login (10 tentativas por IP a cada 5 min)
_LOGIN_ATTEMPTS: dict[str, list[float]] = defaultdict(list)
_RATE_LIMIT_MAX = 10
_RATE_LIMIT_WINDOW = 300


def _is_rate_limited(ip: str) -> bool:
    now = time.monotonic()
    recent = [t for t in _LOGIN_ATTEMPTS[ip] if now - t < _RATE_LIMIT_WINDOW]
    _LOGIN_ATTEMPTS[ip] = recent
    if len(recent) >= _RATE_LIMIT_MAX:
        return True
    recent.append(now)
    return False


def conectar_banco():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "auth_user"),
        password=os.getenv("SENHA_BANCO"),
        database=os.getenv("DB_NAME", "auth_db"),
        cursorclass=pymysql.cursors.DictCursor,
    )


@app.route("/registrar", methods=["POST"])
def registrar_usuario():
    dados = request.get_json(silent=True) or {}
    username = dados.get("username")
    senha_texto_claro = dados.get("senha")

    if not isinstance(username, str) or not isinstance(senha_texto_claro, str):
        return jsonify({"erro": "Username e senha são obrigatórios"}), 400

    username = username.strip()
    if not username or len(username) > 64:
        return jsonify({"erro": "Username inválido (1 a 64 caracteres)"}), 400
    if len(senha_texto_claro) < 8:
        return jsonify({"erro": "A senha deve ter no mínimo 8 caracteres"}), 400

    senha_bytes = senha_texto_claro.encode("utf-8")
    salt = bcrypt.gensalt()
    senha_hash = bcrypt.hashpw(senha_bytes, salt)

    conexao = conectar_banco()
    try:
        with conexao.cursor() as cursor:
            sql = "INSERT INTO usuarios (username, senha_hash) VALUES (%s, %s)"
            cursor.execute(sql, (username, senha_hash.decode("utf-8")))
        conexao.commit()
        return jsonify({"mensagem": "Usuário registrado com sucesso!"}), 201
    except pymysql.err.IntegrityError:
        return jsonify({"erro": "Este username já existe"}), 409
    finally:
        conexao.close()


@app.route("/login", methods=["POST"])
def login_usuario():
    client_ip = request.remote_addr or "unknown"
    if _is_rate_limited(client_ip):
        return jsonify({"erro": "Muitas tentativas de login. Tente novamente em alguns minutos."}), 429

    dados = request.get_json(silent=True) or {}
    username = dados.get("username")
    senha_texto_claro = dados.get("senha")

    if not isinstance(username, str) or not isinstance(senha_texto_claro, str) or not username.strip() or not senha_texto_claro:
        return jsonify({"erro": "Username e senha são obrigatórios"}), 400

    conexao = conectar_banco()
    try:
        with conexao.cursor() as cursor:
            sql = "SELECT senha_hash FROM usuarios WHERE username = %s"
            cursor.execute(sql, (username.strip(),))
            resultado = cursor.fetchone()
    finally:
        conexao.close()

    senha_bytes = senha_texto_claro.encode("utf-8")
    if resultado:
        senha_hash_banco = resultado["senha_hash"].encode("utf-8")
        if bcrypt.checkpw(senha_bytes, senha_hash_banco):
            return jsonify({"mensagem": "🔓 Login aprovado! Acesso concedido."}), 200
    else:
        # Executa comparação dummy para manter tempo de resposta constante
        bcrypt.checkpw(senha_bytes, _DUMMY_HASH)

    return jsonify({"erro": "Credenciais inválidas!"}), 401


if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="127.0.0.1", port=5001, debug=debug_mode)
