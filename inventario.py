from models.models import Equipamento, TipoAtivo, Vulnerabilidade, criar_equipamento
from repository.storage import RepositorioJSON


class Inventario:
    def __init__(self, repositorio: RepositorioJSON):
        self.repositorio = repositorio
        self.ativos: dict[int, Equipamento] = self.repositorio.carregar()

    def existe_id(self, ativo_id: int) -> bool:
        return ativo_id in self.ativos

    def total_ativos(self) -> int:
        return len(self.ativos)

    def cadastrar(
        self,
        ativo_id: int,
        hostname: str,
        responsavel: str,
        setor: str,
        tipo: TipoAtivo,
    ) -> Equipamento:
        if self.existe_id(ativo_id):
            raise ValueError(f"Já existe um ativo com o ID {ativo_id}.")

        novo_ativo = criar_equipamento(
            tipo=tipo,
            ativo_id=ativo_id,
            hostname=hostname,
            responsavel=responsavel,
            setor=setor,
        )
        self.ativos[ativo_id] = novo_ativo
        self.repositorio.salvar(self.ativos)
        return novo_ativo

    def buscar(self, termo: str = "") -> list[Equipamento]:
        termo = termo.strip()
        if not termo:
            return list(self.ativos.values())

        encontrados = []
        for ativo in self.ativos.values():
            if str(ativo.id) == termo or termo.lower() in ativo.hostname.lower():
                encontrados.append(ativo)
        return encontrados

    def obter_por_id(self, ativo_id: int) -> Equipamento | None:
        return self.ativos.get(ativo_id)

    def atualizar(
        self,
        ativo_id: int,
        novo_responsavel: str | None = None,
        novo_setor: str | None = None,
    ) -> bool:
        ativo = self.obter_por_id(ativo_id)
        if not ativo:
            return False

        if novo_responsavel:
            ativo.responsavel = novo_responsavel
        if novo_setor:
            ativo.setor = novo_setor

        self.repositorio.salvar(self.ativos)
        return True

    def remover(self, ativo_id: int) -> bool:
        if ativo_id not in self.ativos:
            return False

        # Também remove os vínculos recebidos, inclusive pelo menu de terminal.
        for ativo in self.ativos.values():
            ativo.dependencias.pop(str(ativo_id), None)
        del self.ativos[ativo_id]
        self.repositorio.salvar(self.ativos)
        return True

    def adicionar_vulnerabilidade(
        self,
        ativo_id: int,
        descricao: str,
        severidade: str,
        status: str,
    ) -> bool:
        ativo = self.obter_por_id(ativo_id)
        if not ativo:
            return False

        vuln = Vulnerabilidade(
            descricao=descricao,
            severidade=severidade,
            status=status if status else "Aberta",
        )
        ativo.adicionar_vulnerabilidade(vuln)
        self.repositorio.salvar(self.ativos)
        return True
