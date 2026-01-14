from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error
from config import Config
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)

def get_db_connection():
    """Cria e retorna uma conexão com o banco de dados MySQL"""
    try:
        connection = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB'],
            port=app.config['MYSQL_PORT'],
            allow_local_infile=True,
            auth_plugin='mysql_native_password'
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Erro ao conectar ao MySQL: {e}")
        return None

def init_db():
    """Inicializa o banco de dados e cria a tabela de exemplo"""
    # Conecta ao MySQL sem especificar o banco (para criar o banco)
    try:
        connection = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            port=app.config['MYSQL_PORT']
        )
    except Error as e:
        print(f"Erro ao conectar ao MySQL: {e}")
        return

    if connection:
        try:
            cursor = connection.cursor()

            # Cria o banco de dados se não existir
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {app.config['MYSQL_DB']}")
            cursor.execute(f"USE {app.config['MYSQL_DB']}")

            # Cria uma tabela de exemplo (usuários)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    idade INT,
                    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.commit()
            print("Banco de dados inicializado com sucesso!")

        except Error as e:
            print(f"Erro ao inicializar o banco de dados: {e}")
        finally:
            cursor.close()
            connection.close()

# Rotas da API

@app.route('/')
def home():
    """Rota inicial da API"""
    return jsonify({
        'mensagem': 'Bem-vindo à API Flask + MySQL',
        'rotas_disponiveis': {
            'GET /usuarios': 'Listar todos os usuários',
            'GET /usuarios/<id>': 'Buscar usuário por ID',
            'POST /usuarios': 'Criar novo usuário',
            'PUT /usuarios/<id>': 'Atualizar usuário',
            'DELETE /usuarios/<id>': 'Deletar usuário'
        }
    })

@app.route('/usuarios', methods=['GET'])
def listar_usuarios():
    """Lista todos os usuários"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'erro': 'Erro ao conectar ao banco de dados'}), 500

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios")
        usuarios = cursor.fetchall()
        return jsonify(usuarios), 200
    except Error as e:
        return jsonify({'erro': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/usuarios/<int:id>', methods=['GET'])
def buscar_usuario(id):
    """Busca um usuário por ID"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'erro': 'Erro ao conectar ao banco de dados'}), 500

    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE id = %s", (id,))
        usuario = cursor.fetchone()

        if usuario:
            return jsonify(usuario), 200
        else:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
    except Error as e:
        return jsonify({'erro': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/usuarios', methods=['POST'])
def criar_usuario():
    """Cria um novo usuário"""
    dados = request.get_json()

    if not dados or 'nome' not in dados or 'email' not in dados:
        return jsonify({'erro': 'Nome e email são obrigatórios'}), 400

    connection = get_db_connection()
    if not connection:
        return jsonify({'erro': 'Erro ao conectar ao banco de dados'}), 500

    try:
        cursor = connection.cursor()
        query = "INSERT INTO usuarios (nome, email, idade) VALUES (%s, %s, %s)"
        valores = (dados['nome'], dados['email'], dados.get('idade'))

        cursor.execute(query, valores)
        connection.commit()

        return jsonify({
            'mensagem': 'Usuário criado com sucesso',
            'id': cursor.lastrowid
        }), 201
    except Error as e:
        return jsonify({'erro': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/usuarios/<int:id>', methods=['PUT'])
def atualizar_usuario(id):
    """Atualiza um usuário existente"""
    dados = request.get_json()

    if not dados:
        return jsonify({'erro': 'Nenhum dado fornecido'}), 400

    connection = get_db_connection()
    if not connection:
        return jsonify({'erro': 'Erro ao conectar ao banco de dados'}), 500

    try:
        cursor = connection.cursor()

        campos = []
        valores = []

        if 'nome' in dados:
            campos.append("nome = %s")
            valores.append(dados['nome'])
        if 'email' in dados:
            campos.append("email = %s")
            valores.append(dados['email'])
        if 'idade' in dados:
            campos.append("idade = %s")
            valores.append(dados['idade'])

        if not campos:
            return jsonify({'erro': 'Nenhum campo para atualizar'}), 400

        valores.append(id)
        query = f"UPDATE usuarios SET {', '.join(campos)} WHERE id = %s"

        cursor.execute(query, valores)
        connection.commit()

        if cursor.rowcount > 0:
            return jsonify({'mensagem': 'Usuário atualizado com sucesso'}), 200
        else:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
    except Error as e:
        return jsonify({'erro': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

@app.route('/usuarios/<int:id>', methods=['DELETE'])
def deletar_usuario(id):
    """Deleta um usuário"""
    connection = get_db_connection()
    if not connection:
        return jsonify({'erro': 'Erro ao conectar ao banco de dados'}), 500

    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM usuarios WHERE id = %s", (id,))
        connection.commit()

        if cursor.rowcount > 0:
            return jsonify({'mensagem': 'Usuário deletado com sucesso'}), 200
        else:
            return jsonify({'erro': 'Usuário não encontrado'}), 404
    except Error as e:
        return jsonify({'erro': str(e)}), 500
    finally:
        cursor.close()
        connection.close()

if __name__ == '__main__':
    # Inicializa o banco de dados antes de iniciar o servidor
    init_db()

    # Inicia o servidor Flask
    app.run(debug=True, host='0.0.0.0', port=5000)