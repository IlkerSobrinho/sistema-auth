from flask import Flask, request, jsonify
import pymysql
import bcrypt
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def conectar_banco():
    return pymysql.connect(
        host='localhost',
        user='auth_user',
        password=os.getenv('SENHA_BANCO'),
        database='auth_db',
        cursorclass=pymysql.cursors.DictCursor
    )
@app.route('/registrar', methods=['POST'])
def registrar_usuario():
    dados = request.get_json()
    username = dados.get('username')
    senha_texto_claro = dados.get('senha')

    if not username or not senha_texto_claro:
        return jsonify({"erro": "Username e senha são obrigatórios"}), 400
    
    senha_bytes = senha_texto_claro.encode('utf-8')
    

    salt = bcrypt.gensalt()
    senha_hash = bcrypt.hashpw(senha_bytes, salt)

    
    try:
        conexao = conectar_banco() 
        cursor = conexao.cursor()
    
        sql = "INSERT INTO usuarios (username, senha_hash) VALUES (%s, %s)"
        cursor.execute(sql, (username, senha_hash.decode('utf-8')))

        conexao.commit()
        conexao.close()
        

        return jsonify({"mensagem": "Usuário registrado com sucesso!"}), 201


    except pymysql.err.IntegrityError:
        return jsonify({"erro": "Este username já existe"}), 409


@app.route('/login', methods=['POST'])
def login_usuario():
    dados = request.get_json()
    username = dados.get('username')
    senha_texto_claro = dados.get('senha')

    if not username or not senha_texto_claro:
        return jsonify({"erro": "Username e senha são obrigatórios"}), 400

    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    
    sql = "SELECT senha_hash FROM usuarios WHERE username = %s"
    cursor.execute(sql, (username,))
    resultado = cursor.fetchone()
    conexao.close()

    
    if resultado:
        senha_hash_banco = resultado['senha_hash'].encode('utf-8')
        senha_bytes = senha_texto_claro.encode('utf-8')
        
        
        if bcrypt.checkpw(senha_bytes, senha_hash_banco):
            return jsonify({"mensagem": "🔓 Login aprovado! Acesso concedido."}), 200
        else:
            
            return jsonify({"erro": "Credenciais inválidas!"}), 401
    else:
        return jsonify({"erro": "Credenciais inválidas!"}), 401
    
if __name__ == '__main__':

    app.run(debug=True, port=5001)