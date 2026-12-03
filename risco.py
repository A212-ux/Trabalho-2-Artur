"""Cálculo de risco separado da interface para facilitar o estudo e os testes."""
import numpy as np

# O programa original usa nomes em vez de notas CVSS. Esta escala é uma
# aproximação didática, não uma conversão oficial para CVSS.
NOTAS = {"Baixa": 2.0, "Média": 5.0, "Alta": 8.0, "Crítica": 10.0}


def calcular_riscos(ativos):
    """Monta b e A, verifica o sistema e devolve os resultados por ID."""
    ativos = list(ativos)
    if not ativos:
        return {}, None
    posicoes = {ativo.id: i for i, ativo in enumerate(ativos)}
    matriz = np.zeros((len(ativos), len(ativos)))
    proprio = np.zeros(len(ativos))
    for i, ativo in enumerate(ativos):
        # Cada vulnerabilidade da lista pertence ao equipamento: somar suas
        # notas equivale a multiplicar a linha de incidência M pelo vetor v.
        # O fator polimórfico já existente pondera essa soma.
        for vulnerabilidade in ativo.vulnerabilidades:
            if vulnerabilidade.severidade not in NOTAS:
                return {}, f"Severidade desconhecida no ativo {ativo.hostname}: {vulnerabilidade.severidade}."
            proprio[i] += NOTAS[vulnerabilidade.severidade]
        proprio[i] *= ativo.fator_exposicao
        for destino, peso in ativo.dependencias.items():
            try:
                destino_id = int(destino)
                peso = float(peso)
            except (ValueError, TypeError):
                return {}, f"Dependência inválida no ativo {ativo.hostname}."
            if destino_id not in posicoes or destino_id == ativo.id or not np.isfinite(peso) or not 0 <= peso < 1:
                return {}, f"Dependência inválida no ativo {ativo.hostname}."
            matriz[i, posicoes[destino_id]] = peso

    sistema = np.eye(len(ativos)) - matriz
    # O número de condição identifica matrizes singulares e quase singulares;
    # nesses casos, uma resposta numérica poderia dar falsa segurança.
    condicao = np.linalg.cond(sistema)
    if not np.isfinite(condicao) or condicao > 1e12:
        return {}, "O sistema não é invertível ou está próximo da singularidade. Revise as dependências."
    try:
        efetivo = np.linalg.solve(sistema, proprio)
    except np.linalg.LinAlgError:
        return {}, "O sistema não é invertível. Revise as dependências."
    return {ativo.id: {"proprio": proprio[i], "efetivo": efetivo[i]} for i, ativo in enumerate(ativos)}, None
