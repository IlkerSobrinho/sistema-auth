<div align="center">
  <h2>🔒 Sistema de Autenticação Segura (Blue Team Lab)</h2>
  <img src="https://media1.giphy.com/media/v1.Y2lkPTc5MGI3NjExM3Y2bXF5bzIzZ2hxaXF6aHhzYnl6dDJ5eTN6YWJ4aWV3bnhxZ2p4ZSZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/L2g6EaG5Y5zKkX1I5W/giphy.gif" width="150" alt="Security GIF" />
  <br>
  <p><i>Laboratório prático de Cibersegurança focado em Identity and Access Management (IAM) e Criptografia.</i></p>
</div>

---

### 🕵️‍♂️ Sobre o Projeto
Este projeto foi desenvolvido como um laboratório isolado para aplicar conceitos de **Blue Team** na proteção de credenciais. O objetivo central é criar uma API de autenticação que neutralize ataques de vazamento de banco de dados e uso de Rainbow Tables, aplicando as melhores práticas de hardening e OPSEC.

#### 🛡️ Pilares de Segurança Aplicados:
- **Hashing Irreversível:** Uso da biblioteca `bcrypt` para transformar senhas em hashes matematicamente indecifráveis.
- **Salting Dinâmico:** Geração automática de *Salts* únicos para cada usuário, invalidando ataques por Rainbow Tables.
- **Isolamento de Credenciais:** Configuração de variáveis de ambiente (`.env`) para impedir o vazamento de chaves do banco de dados no código-fonte (Prevenção de Hardcoded Passwords).
- **Hardening de Banco de Dados:** Criação de usuário restrito no MariaDB, evitando o uso do `root` para operações da API.
- **Respostas Criptografadas (OPSEC):** Padronização de mensagens de erro ("Credenciais inválidas") para evitar a enumeração de usuários por atacantes.

### 🛠️ Tecnologias Utilizadas
<div style="display: flex; flex-wrap: wrap; gap: 10px;">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Flask" src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white">
  <img alt="Bcrypt" src="https://img.shields.io/badge/Bcrypt-4C4A73?style=for-the-badge&logo=springsecurity&logoColor=white">
  <img alt="MariaDB" src="https://img.shields.io/badge/MariaDB-003545?style=for-the-badge&logo=mariadb&logoColor=white">
  <img alt="Linux Mint" src="https://img.shields.io/badge/Linux_Mint-87A652?style=for-the-badge&logo=linux-mint&logoColor=white">
</div>

<br>

### ⚙️ Como Rodar o Laboratório Localmente

1. Clone o repositório:
   ```Bash
   git clone [https://github.com/IlkerSobrinho/sistema-auth.git](https://github.com/IlkerSobrinho/sistema-auth.git)
    ```
 2. Crie e ative o ambiente virtual:
    ```Bash

    python3 -m venv venv
    source venv/bin/activate
    ```
 3. Instale as dependências:
    ``` Bash

    pip install -r requirements.txt
    ```

4.  Configure o arquivo .env com a senha do banco:
    ```Snippet de código

    SENHA_BANCO=sua_senha_segura_aqui
    ```
5.  Inicie o servidor (Porta 5001):
    ```Bash

    python app.py
    ```