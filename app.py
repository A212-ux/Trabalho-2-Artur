"""Interface web para o inventário original; o menu de terminal continua disponível."""
import math
import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for
from inventario import Inventario
from models.models import TipoAtivo
from repository.storage import RepositorioJSON
from risco import calcular_riscos

app = Flask(__name__)
# Em uso real, defina uma chave própria na variável de ambiente.
app.secret_key = os.environ.get("SECRET_KEY", "chave-local-para-estudo")
CAMINHO = os.environ.get("INVENTARIO_JSON", str(Path(__file__).with_name("ativos_db.json")))


def inventario_atual():
    # Recarregar em cada pedido mantém a interface compatível com o JSON original.
    return Inventario(RepositorioJSON(CAMINHO))


@app.get("/")
def inicio():
    inventario = inventario_atual()
    busca = request.args.get("busca", "").strip()
    ativos = inventario.buscar(busca)
    riscos, erro_risco = calcular_riscos(inventario.ativos.values())
    # O destaque considera todos os ativos, mesmo quando há uma busca na tela.
    todos = list(inventario.ativos.values())
    com_risco = [ativo for ativo in todos if ativo.id in riscos]
    destaque = max(com_risco, key=lambda ativo: riscos[ativo.id]["efetivo"], default=None)
    return render_template("index.html", ativos=ativos, todos=todos,
                           busca=busca, riscos=riscos, erro_risco=erro_risco,
                           destaque=destaque, tipos=TipoAtivo, total=inventario.total_ativos())


@app.post("/ativos")
def cadastrar():
    inventario = inventario_atual()
    try:
        ativo_id = int(request.form.get("id", ""))
        tipo = TipoAtivo(int(request.form.get("tipo", "")))
        hostname = request.form.get("hostname", "").strip()
        responsavel = request.form.get("responsavel", "").strip()
        setor = request.form.get("setor", "").strip()
        if ativo_id < 0 or not all([hostname, responsavel, setor]):
            raise ValueError("Informe um ID não negativo e preencha todos os campos.")
        inventario.cadastrar(ativo_id, hostname, responsavel, setor, tipo)
        flash("Ativo cadastrado com sucesso.", "sucesso")
    except ValueError as erro:
        flash(f"Não foi possível cadastrar: {erro}", "erro")
    return redirect(url_for("inicio"))


@app.post("/ativos/<int:ativo_id>/editar")
def editar(ativo_id):
    inventario = inventario_atual()
    responsavel = request.form.get("responsavel", "").strip()
    setor = request.form.get("setor", "").strip()
    if not responsavel or not setor:
        flash("Preencha responsável e setor.", "erro")
    elif inventario.atualizar(ativo_id, responsavel, setor):
        flash("Ativo atualizado.", "sucesso")
    else:
        flash("Ativo não encontrado.", "erro")
    return redirect(url_for("inicio"))


@app.post("/ativos/<int:ativo_id>/remover")
def remover(ativo_id):
    inventario = inventario_atual()
    if not inventario.obter_por_id(ativo_id):
        flash("Ativo não encontrado.", "erro")
    else:
        # A limpeza das dependências fica no inventário, compartilhada com o terminal.
        inventario.remover(ativo_id)
        flash("Ativo removido e dependências associadas atualizadas.", "sucesso")
    return redirect(url_for("inicio"))


@app.post("/ativos/<int:ativo_id>/vulnerabilidades")
def vulnerabilidade(ativo_id):
    inventario = inventario_atual()
    descricao = request.form.get("descricao", "").strip()
    severidade = request.form.get("severidade", "")
    status = request.form.get("status", "")
    if not descricao or severidade not in ("Baixa", "Média", "Alta", "Crítica") or status not in ("Aberta", "Em tratamento", "Corrigida", "Risco aceito"):
        flash("Confira a descrição, a severidade e o status.", "erro")
    elif inventario.adicionar_vulnerabilidade(ativo_id, descricao, severidade, status):
        flash("Vulnerabilidade associada ao ativo.", "sucesso")
    else:
        flash("Ativo não encontrado.", "erro")
    return redirect(url_for("inicio"))


@app.post("/ativos/<int:ativo_id>/dependencias")
def dependencia(ativo_id):
    inventario = inventario_atual()
    ativo = inventario.obter_por_id(ativo_id)
    try:
        destino = int(request.form.get("destino", ""))
        peso = float(request.form.get("peso", "").replace(",", "."))
        if not ativo or not inventario.obter_por_id(destino) or destino == ativo_id:
            raise ValueError("Escolha outro ativo existente.")
        if not math.isfinite(peso) or not 0 <= peso < 1:
            raise ValueError("O peso deve ser maior ou igual a zero e menor que 1.")
        # A soma inferior a 1 em cada linha garante a invertibilidade de I - A.
        soma = sum(float(v) for k, v in ativo.dependencias.items() if k != str(destino)) + peso
        if soma >= 1:
            raise ValueError("A soma dos pesos das dependências deve ser menor que 1.")
        ativo.dependencias[str(destino)] = peso
        inventario.repositorio.salvar(inventario.ativos)
        flash("Dependência registrada.", "sucesso")
    except ValueError as erro:
        flash(f"Não foi possível registrar: {erro}", "erro")
    return redirect(url_for("inicio"))


@app.post("/ativos/<int:ativo_id>/dependencias/<int:destino>/remover")
def remover_dependencia(ativo_id, destino):
    inventario = inventario_atual()
    ativo = inventario.obter_por_id(ativo_id)
    if ativo and str(destino) in ativo.dependencias:
        del ativo.dependencias[str(destino)]
        inventario.repositorio.salvar(inventario.ativos)
        flash("Dependência removida.", "sucesso")
    else:
        flash("Dependência não encontrada.", "erro")
    return redirect(url_for("inicio"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
