from enum import Enum


class TipoAtivo(Enum):
    NOTEBOOK = 1
    SERVIDOR = 2
    ROTEADOR = 3
    SOFTWARE_LICENCIADO = 4


class Vulnerabilidade:
    def __init__(self, descricao: str, severidade: str = "Média", status: str = "Aberta"):
        self.descricao = descricao
        self.severidade = severidade
        self.status = status

    def to_dict(self) -> dict:
        return {
            "descricao": self.descricao,
            "severidade": self.severidade,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, dados: dict) -> "Vulnerabilidade":
        return cls(
            descricao=dados.get("descricao", ""),
            severidade=dados.get("severidade", "Média"),
            status=dados.get("status", "Aberta"),
        )


class Equipamento:
    """Classe base que representa um ativo/equipamento no inventário."""

    def __init__(
        self,
        ativo_id: int,
        hostname: str,
        responsavel: str,
        setor: str,
        vulnerabilidades: list[Vulnerabilidade] | None = None,
        dependencias: dict[str, float] | None = None,
    ):
        self.id = ativo_id
        self.hostname = hostname
        self.responsavel = responsavel
        self.setor = setor
        self.vulnerabilidades = vulnerabilidades if vulnerabilidades is not None else []
        # Já deixa o campo preparado para persistir dependências no mesmo JSON (Requisito 2 / Seção 2)
        self.dependencias = dependencias if dependencias is not None else {}

    @property
    def tipo(self) -> TipoAtivo:
        raise NotImplementedError("Subclasses devem definir o tipo de ativo.")

    @property
    def fator_exposicao(self) -> float:
        """Polimorfismo: cada tipo de equipamento pode ponderar seu risco próprio."""
        return 1.0

    def adicionar_vulnerabilidade(self, vulnerabilidade: Vulnerabilidade) -> None:
        self.vulnerabilidades.append(vulnerabilidade)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "hostname": self.hostname,
            "responsavel": self.responsavel,
            "setor": self.setor,
            "tipo": self.tipo.name,
            "fator_exposicao": self.fator_exposicao,
            "vulnerabilidades": [v.to_dict() for v in self.vulnerabilidades],
            "dependencias": self.dependencias,
        }

    @classmethod
    def from_dict(cls, dados: dict) -> "Equipamento":
        tipo_str = dados.get("tipo", "NOTEBOOK")
        tipo_enum = TipoAtivo[tipo_str]
        vulns = [Vulnerabilidade.from_dict(v) for v in dados.get("vulnerabilidades", [])]
        dependencias = dados.get("dependencias", {})

        return criar_equipamento(
            tipo=tipo_enum,
            ativo_id=int(dados["id"]),
            hostname=dados["hostname"],
            responsavel=dados["responsavel"],
            setor=dados["setor"],
            vulnerabilidades=vulns,
            dependencias=dependencias,
        )


class Notebook(Equipamento):
    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.NOTEBOOK

    @property
    def fator_exposicao(self) -> float:
        return 1.0


class Servidor(Equipamento):
    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.SERVIDOR

    @property
    def fator_exposicao(self) -> float:
        return 1.3


class Roteador(Equipamento):
    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.ROTEADOR

    @property
    def fator_exposicao(self) -> float:
        return 1.2


class SoftwareLicenciado(Equipamento):
    @property
    def tipo(self) -> TipoAtivo:
        return TipoAtivo.SOFTWARE_LICENCIADO

    @property
    def fator_exposicao(self) -> float:
        return 1.1


def criar_equipamento(
    tipo: TipoAtivo,
    ativo_id: int,
    hostname: str,
    responsavel: str,
    setor: str,
    vulnerabilidades: list[Vulnerabilidade] | None = None,
    dependencias: dict[str, float] | None = None,
) -> Equipamento:
    """Fábrica que instancia a subclasse correspondente ao TipoAtivo."""
    mapa_classes = {
        TipoAtivo.NOTEBOOK: Notebook,
        TipoAtivo.SERVIDOR: Servidor,
        TipoAtivo.ROTEADOR: Roteador,
        TipoAtivo.SOFTWARE_LICENCIADO: SoftwareLicenciado,
    }
    classe_alvo = mapa_classes[tipo]
    return classe_alvo(
        ativo_id=ativo_id,
        hostname=hostname,
        responsavel=responsavel,
        setor=setor,
        vulnerabilidades=vulnerabilidades,
        dependencias=dependencias,
    )
