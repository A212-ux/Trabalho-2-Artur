import json
import os
from models.models import Equipamento


class RepositorioJSON:
    def __init__(self, caminho_arquivo: str = "ativos_db.json"):
        self.caminho_arquivo = caminho_arquivo

    def carregar(self) -> dict[int, Equipamento]:
        ativos: dict[int, Equipamento] = {}
        if not os.path.exists(self.caminho_arquivo):
            return ativos

        with open(self.caminho_arquivo, "r", encoding="utf-8") as f:
            conteudo = f.read().strip()
            if not conteudo:
                return ativos
            lista_dados = json.loads(conteudo)

        for item in lista_dados:
            equipamento = Equipamento.from_dict(item)
            ativos[equipamento.id] = equipamento

        return ativos

    def salvar(self, ativos: dict[int, Equipamento]) -> None:
        lista_objetos = [ativo.to_dict() for ativo in ativos.values()]
        with open(self.caminho_arquivo, "w", encoding="utf-8") as f:
            json.dump(lista_objetos, f, ensure_ascii=False, indent=2)
