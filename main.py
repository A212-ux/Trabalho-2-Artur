from inventario import Inventario
from repository.storage import RepositorioJSON
from services import Service

def main() -> None:
    repositorio = RepositorioJSON("ativos_db.json")
    inventario = Inventario(repositorio)
    service = Service()

    while True:
        print("\n==============================================")
        print("   SISTEMA DE INVENTÁRIO DE CIBERSEGURANÇA    ")
        print("==============================================")
        print(f" Status da Base: {inventario.total_ativos()} ativo(s) cadastrado(s)")
        print("----------------------------------------------")
        print("1. Cadastrar Ativo")
        print("2. Consultar Ativos e Vulnerabilidades")
        print("3. Atualizar Ativo")
        print("4. Remover Ativo")
        print("5. Adicionar Vulnerabilidade a um Ativo")
        print("6. Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            service.fluxo_cadastrar(inventario)
        elif opcao == "2":
            service.fluxo_consultar(inventario)
        elif opcao == "3":
            service.fluxo_atualizar(inventario)
        elif opcao == "4":
            service.fluxo_remover(inventario)
        elif opcao == "5":
            service.fluxo_adicionar_vulnerabilidade(inventario)
        elif opcao == "6":
            print("Saindo do sistema!")
            break
        else:
            print("Opção inválida! Escolha um número de 1 a 6.")


if __name__ == "__main__":
    main()
