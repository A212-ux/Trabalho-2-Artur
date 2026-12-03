from models.models import TipoAtivo
from inventario import Inventario

class Service:

    def fluxo_cadastrar(self, inventario: Inventario) -> None:
        print("\n--- Cadastrar Novo Ativo ---")
        while True:
            try:
                ativo_id = int(input("ID único (número inteiro): "))
                if inventario.existe_id(ativo_id):
                    print("Erro: Já existe um ativo com esse ID.")
                    continue
                break
            except ValueError:
                print("Digite um número inteiro válido.")

        hostname = input("Hostname / Nome do ativo: ").strip()
        responsavel = input("Responsável: ").strip()
        setor = input("Setor / localização: ").strip()

        print("\nTipos de Ativos:")
        for tipo in TipoAtivo:
            print(f"[{tipo.value}] {tipo.name.replace('_', ' ')}")

        while True:
            try:
                tipo_escolhido = int(input("Escolha o número do tipo de ativo (1 a 4): "))
                tipo_obj = TipoAtivo(tipo_escolhido)
                break
            except ValueError:
                print("Escolha um número válido entre 1 e 4.")

        inventario.cadastrar(ativo_id, hostname, responsavel, setor, tipo_obj)
        print("Ativo cadastrado com sucesso!")


    def fluxo_consultar(self, inventario: Inventario) -> None:
        print("\n--- Consultar Ativos ---")
        if inventario.total_ativos() == 0:
            print("Nenhum ativo cadastrado na base.")
            return

        busca = input("Digite o ID ou o Hostname do ativo (ou deixe em branco para ver todos): ").strip()
        encontrados = inventario.buscar(busca)

        if not encontrados:
            print("Nenhum ativo encontrado.")
            return

        for a in encontrados:
            print(
                f"\nID: {a.id} | Hostname: {a.hostname} | Responsável: {a.responsavel} "
                f"| Setor: {a.setor} | Tipo: {a.tipo.name} | Fator Exposição: {a.fator_exposicao}"
            )
            print("Vulnerabilidades associadas:")
            if not a.vulnerabilidades:
                print("  -> O ativo está sem vulnerabilidades registradas.")
            else:
                for v in a.vulnerabilidades:
                    print(f"  - Descrição: {v.descricao} | Severidade: {v.severidade} | Status: {v.status}")


    def fluxo_atualizar(self, inventario: Inventario) -> None:
        print("\n--- Atualizar Ativo ---")
        try:
            ativo_id = int(input("Digite o ID do ativo que deseja atualizar: "))
        except ValueError:
            print("ID inválido.")
            return

        ativo = inventario.obter_por_id(ativo_id)
        if not ativo:
            print("Ativo não encontrado.")
            return

        print(f"Atualizando ativo: {ativo.hostname} (Deixe em branco para manter o valor atual)")
        novo_resp = input(f"Novo responsável [{ativo.responsavel}]: ").strip()
        novo_setor = input(f"Novo setor [{ativo.setor}]: ").strip()

        inventario.atualizar(ativo_id, novo_resp or None, novo_setor or None)
        print("Ativo atualizado com sucesso!")


    def fluxo_remover(self, inventario: Inventario) -> None:
        print("\n--- Remover Ativo ---")
        try:
            ativo_id = int(input("Digite o ID do ativo que deseja remover: "))
        except ValueError:
            print("ID inválido.")
            return

        if inventario.remover(ativo_id):
            print("Ativo e suas vulnerabilidades removidos com sucesso!")
        else:
            print("Ativo não encontrado.")


    def fluxo_adicionar_vulnerabilidade(self, inventario: Inventario) -> None:
        print("\n--- Cadastrar Vulnerabilidade ---")
        try:
            ativo_id = int(input("Digite o ID do ativo para associar a vulnerabilidade: "))
        except ValueError:
            print("ID inválido.")
            return

        if not inventario.existe_id(ativo_id):
            print("Ativo não encontrado.")
            return

        descricao = input("Descrição da vulnerabilidade: ").strip()

        print("Severidades: [1] Baixa  [2] Média  [3] Alta  [4] Crítica")
        sev_op = input("Escolha a severidade (Baixa/Média/Alta/Crítica): ").strip().capitalize()
        if sev_op not in ["Baixa", "Média", "Alta", "Crítica"]:
            sev_op = "Média"

        print("Status: [1] Aberta  [2] Em tratamento  [3] Corrigida  [4] Risco aceito")
        status_op = input("Digite o status: ").strip()

        inventario.adicionar_vulnerabilidade(ativo_id, descricao, sev_op, status_op)
        print("Vulnerabilidade associada com sucesso!")
