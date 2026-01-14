import requests
import json

# URL base da API
BASE_URL = "http://localhost:5000"

def linha():
    """Imprime uma linha separadora"""
    print("-" * 60)

def exibir_menu():
    """Exibe o menu de opções"""
    linha()
    print("CLIENTE API - GERENCIAMENTO DE USUÁRIOS")
    linha()
    print("1 - Listar todos os usuários")
    print("2 - Buscar usuário por ID")
    print("3 - Criar novo usuário")
    print("4 - Atualizar usuário")
    print("5 - Deletar usuário")
    print("6 - Informações da API")
    print("0 - Sair")
    linha()

def listar_usuarios():
    """Lista todos os usuários"""
    try:
        response = requests.get(f"{BASE_URL}/usuarios")

        if response.status_code == 200:
            usuarios = response.json()

            if len(usuarios) == 0:
                print("\nNenhum usuário cadastrado.")
            else:
                print(f"\n{len(usuarios)} usuário(s) encontrado(s):\n")
                for usuario in usuarios:
                    print(f"ID: {usuario['id']}")
                    print(f"Nome: {usuario['nome']}")
                    print(f"Email: {usuario['email']}")
                    print(f"Idade: {usuario.get('idade', 'Não informada')}")
                    print(f"Criado em: {usuario['criado_em']}")
                    print("-" * 40)
        else:
            print(f"\nErro: {response.json()}")
    except Exception as e:
        print(f"\nErro ao conectar com a API: {e}")

def buscar_usuario():
    """Busca um usuário por ID"""
    try:
        id_usuario = input("\nDigite o ID do usuário: ")
        response = requests.get(f"{BASE_URL}/usuarios/{id_usuario}")

        if response.status_code == 200:
            usuario = response.json()
            print("\nUsuário encontrado:")
            print(f"ID: {usuario['id']}")
            print(f"Nome: {usuario['nome']}")
            print(f"Email: {usuario['email']}")
            print(f"Idade: {usuario.get('idade', 'Não informada')}")
            print(f"Criado em: {usuario['criado_em']}")
        elif response.status_code == 404:
            print("\nUsuário não encontrado!")
        else:
            print(f"\nErro: {response.json()}")
    except Exception as e:
        print(f"\nErro ao conectar com a API: {e}")

def criar_usuario():
    """Cria um novo usuário"""
    try:
        print("\n--- Criar Novo Usuário ---")
        nome = input("Nome: ")
        email = input("Email: ")
        idade = input("Idade (pressione Enter para pular): ")

        dados = {
            "nome": nome,
            "email": email
        }

        if idade:
            dados["idade"] = int(idade)

        response = requests.post(
            f"{BASE_URL}/usuarios",
            headers={"Content-Type": "application/json"},
            data=json.dumps(dados)
        )

        if response.status_code == 201:
            resultado = response.json()
            print(f"\n✓ {resultado['mensagem']}")
            print(f"ID do novo usuário: {resultado['id']}")
        else:
            print(f"\nErro: {response.json()}")
    except Exception as e:
        print(f"\nErro ao conectar com a API: {e}")

def atualizar_usuario():
    """Atualiza um usuário existente"""
    try:
        id_usuario = input("\nDigite o ID do usuário a atualizar: ")

        print("\nDeixe em branco os campos que não deseja alterar")
        nome = input("Novo nome: ")
        email = input("Novo email: ")
        idade = input("Nova idade: ")

        dados = {}

        if nome:
            dados["nome"] = nome
        if email:
            dados["email"] = email
        if idade:
            dados["idade"] = int(idade)

        if not dados:
            print("\nNenhum dado para atualizar!")
            return

        response = requests.put(
            f"{BASE_URL}/usuarios/{id_usuario}",
            headers={"Content-Type": "application/json"},
            data=json.dumps(dados)
        )

        if response.status_code == 200:
            print(f"\n✓ {response.json()['mensagem']}")
        elif response.status_code == 404:
            print("\nUsuário não encontrado!")
        if response.status_code == 200:
            print(f"\n✓ {response.json()['mensagem']}")
        elif response.status_code == 404:
            print("\nUsuário não encontrado!")
        else:
            print(f"\nErro: {response.json()}")
    except Exception as e:
        print(f"\nErro ao conectar com a API: {e}")

def deletar_usuario():
    """Deleta um usuário"""
    try:
        id_usuario = input("\nDigite o ID do usuário a deletar: ")

        confirmacao = input(f"Tem certeza que deseja deletar o usuário {id_usuario}? (s/n): ")

        if confirmacao.lower() != 's':
            print("\nOperação cancelada!")
            return

        response = requests.delete(f"{BASE_URL}/usuarios/{id_usuario}")

        if response.status_code == 200:
            print(f"\n✓ {response.json()['mensagem']}")
        elif response.status_code == 404:
            print("\nUsuário não encontrado!")
        else:
            print(f"\nErro: {response.json()}")
    except Exception as e:
        print(f"\nErro ao conectar com a API: {e}")

def info_api():
    """Exibe informações da API"""
    try:
        response = requests.get(f"{BASE_URL}/")

        if response.status_code == 200:
            info = response.json()
            print(f"\n{info['mensagem']}\n")
            print("Rotas disponíveis:")
            for rota, descricao in info['rotas_disponiveis'].items():
                print(f"  {rota}: {descricao}")
        else:
            print(f"\nErro: {response.json()}")
    except Exception as e:
        print(f"\nErro ao conectar com a API: {e}")
        print("\nCertifique-se de que o servidor Flask está rodando!")
        print("Execute: python app.py")

def main():
    """Função principal do cliente"""
    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            listar_usuarios()
        elif opcao == "2":
            buscar_usuario()
        elif opcao == "3":
            criar_usuario()
        elif opcao == "4":
            atualizar_usuario()
        elif opcao == "5":
            deletar_usuario()
        elif opcao == "6":
            info_api()
        elif opcao == "0":
            print("\nSaindo... Até logo!")
            break
        else:
            print("\nOpção inválida! Tente novamente.")

        input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    print("\n=== INICIANDO CLIENTE DA API ===\n")
    print("Certifique-se de que o servidor Flask está rodando!")
    print("(Execute: python app.py em outro terminal)\n")

    try:
        main()
    except KeyboardInterrupt:
        print("\n\nPrograma interrompido pelo usuário. Até logo!")  