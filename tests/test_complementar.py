"""Testes adicionais dos contratos de dados, formulários e riscos."""
import json
import os
import tempfile
import unittest

import app as web
from inventario import Inventario
from models.models import TipoAtivo, Vulnerabilidade
from repository.storage import RepositorioJSON
from risco import calcular_riscos


class TestesComplementares(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.anterior = web.CAMINHO
        web.CAMINHO = os.path.join(self.pasta.name, 'inventario.json')
        web.app.config.update(TESTING=True)
        self.cliente = web.app.test_client()

    def tearDown(self):
        web.CAMINHO = self.anterior
        self.pasta.cleanup()

    def post(self, rota, dados):
        return self.cliente.post(rota, data=dados, follow_redirects=True)

    def cadastrar(self, numero, nome='Ativo', tipo=1):
        return self.post('/ativos', {'id': numero, 'hostname': nome, 'responsavel': 'Ana', 'setor': 'Rede', 'tipo': tipo})

    def carregar(self):
        return Inventario(RepositorioJSON(web.CAMINHO))

    def test_inventario_vazio_e_busca_sem_resultado(self):
        r = self.cliente.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('Cadastre um ativo'.encode(), r.data)
        self.cadastrar(1, 'Alfa')
        r = self.cliente.get('/?busca=inexistente')
        self.assertIn('Nenhum ativo encontrado'.encode(), r.data)

    def test_validacao_de_cadastro(self):
        valido = {'id':'7', 'hostname':'Alfa', 'responsavel':'Ana', 'setor':'Rede', 'tipo':'1'}
        for mudanca in ({'id':'-1'}, {'id':'abc'}, {'tipo':'999'}, {'hostname':'   '}, {'responsavel':''}, {'setor':''}):
            with self.subTest(mudanca=mudanca):
                dados = {**valido, **mudanca}
                r = self.post('/ativos', dados)
                self.assertIn('Não foi possível cadastrar'.encode(), r.data)
                self.assertEqual(self.carregar().total_ativos(), 0)
        self.cadastrar(7, 'Alfa')
        self.assertIn('Já existe'.encode(), self.cadastrar(7, 'Outro').data)
        self.assertEqual(self.carregar().total_ativos(), 1)

    def test_tipos_fatores_e_persistencia(self):
        for numero, fator in enumerate((1.0, 1.3, 1.2, 1.1), 1):
            self.cadastrar(numero, f'Equipamento {numero}', numero)
            self.post(f'/ativos/{numero}/vulnerabilidades', {'descricao':'Falha', 'severidade':'Alta', 'status':'Corrigida'})
        inventario = self.carregar()
        resultados, erro = calcular_riscos(inventario.ativos.values())
        self.assertIsNone(erro)
        for numero, fator in enumerate((1.0, 1.3, 1.2, 1.1), 1):
            self.assertAlmostEqual(resultados[numero]['proprio'], 8 * fator)
            self.assertAlmostEqual(resultados[numero]['efetivo'], 8 * fator)
        with open(web.CAMINHO, encoding='utf-8') as arquivo:
            self.assertEqual(len(json.load(arquivo)), 4)

    def test_validacao_vulnerabilidades(self):
        self.cadastrar(1)
        for dados in ({'descricao':'', 'severidade':'Alta','status':'Aberta'}, {'descricao':'Falha','severidade':'11','status':'Aberta'}, {'descricao':'Falha','severidade':'Alta','status':'Invalido'}):
            with self.subTest(dados=dados):
                self.assertIn('Confira'.encode(), self.post('/ativos/1/vulnerabilidades', dados).data)
        self.assertEqual(len(self.carregar().obter_por_id(1).vulnerabilidades), 0)
        r = self.post('/ativos/99/vulnerabilidades', {'descricao':'Falha','severidade':'Alta','status':'Aberta'})
        self.assertIn('Ativo não encontrado'.encode(), r.data)

    def test_pesos_e_remocao_de_dependencias(self):
        for numero in (1,2,3): self.cadastrar(numero)
        for destino, peso in ((1,'0.5'),(99,'0.5'),(2,'-0.1'),(2,'1'),(2,'nan'),(2,'inf'),(2,'abc')):
            with self.subTest(destino=destino,peso=peso):
                r = self.post('/ativos/1/dependencias', {'destino':destino,'peso':peso})
                self.assertIn('Não foi possível registrar'.encode(), r.data)
                self.assertEqual(self.carregar().obter_por_id(1).dependencias, {})
        self.post('/ativos/1/dependencias', {'destino':2,'peso':'0,6'})
        r=self.post('/ativos/1/dependencias', {'destino':3,'peso':'0.4'})
        self.assertIn('soma dos pesos'.encode(), r.data)
        self.assertEqual(self.carregar().obter_por_id(1).dependencias, {'2':0.6})
        self.post('/ativos/1/dependencias/2/remover', {})
        self.assertEqual(self.carregar().obter_por_id(1).dependencias, {})
        self.assertIn('Dependência não encontrada'.encode(), self.post('/ativos/1/dependencias/2/remover', {}).data)

    def test_cadeia_de_tres_ativos_conferida_manualmente(self):
        # C tem 8; B recebe 1/2 de C = 4; A recebe 1/4 de B = 1.
        for numero in (1,2,3): self.cadastrar(numero)
        self.post('/ativos/3/vulnerabilidades', {'descricao':'Falha','severidade':'Alta','status':'Aberta'})
        self.post('/ativos/2/dependencias', {'destino':3,'peso':'0.5'})
        self.post('/ativos/1/dependencias', {'destino':2,'peso':'0.25'})
        resultado, erro=calcular_riscos(self.carregar().ativos.values())
        self.assertIsNone(erro)
        for numero, esperado in ((1,1),(2,4),(3,8)):
            self.assertAlmostEqual(resultado[numero]['efetivo'], esperado)

    def test_severidades_didaticas(self):
        for indice, (severidade, esperado) in enumerate((('Baixa',2),('Média',5),('Alta',8),('Crítica',10)), 1):
            self.cadastrar(indice)
            self.post(f'/ativos/{indice}/vulnerabilidades', {'descricao':'Falha','severidade':severidade,'status':'Aberta'})
        resultados, erro=calcular_riscos(self.carregar().ativos.values())
        self.assertIsNone(erro)
        for indice, esperado in enumerate((2,5,8,10),1):
            self.assertAlmostEqual(resultados[indice]['proprio'], esperado)

    def test_matriz_quase_singular_e_dados_inconsistentes(self):
        for numero in (1,2): self.cadastrar(numero)
        inventario=self.carregar()
        inventario.ativos[1].dependencias={'2':0.9999999999999}
        inventario.ativos[2].dependencias={'1':0.9999999999999}
        resultado, erro=calcular_riscos(inventario.ativos.values())
        self.assertEqual(resultado,{})
        self.assertIn('singularidade',erro)
        inventario.ativos[1].dependencias={'3':0.5}
        resultado, erro=calcular_riscos(inventario.ativos.values())
        self.assertEqual(resultado,{})
        self.assertIn('Dependência inválida',erro)
        inventario.ativos[1].dependencias={}
        inventario.ativos[2].dependencias={}
        inventario.ativos[1].vulnerabilidades=[Vulnerabilidade('Falha','Desconhecida')]
        resultado, erro=calcular_riscos(inventario.ativos.values())
        self.assertEqual(resultado,{})
        self.assertIn('Severidade desconhecida',erro)

    def test_edicao_remocao_e_busca(self):
        self.cadastrar(1,'Alfa')
        self.cadastrar(2,'Bravo')
        self.post('/ativos/2/dependencias', {'destino':1,'peso':'0.4'})
        self.assertIn('Preencha'.encode(),self.post('/ativos/1/editar',{'responsavel':'','setor':'Rede'}).data)
        self.assertIn('Ativo não encontrado'.encode(),self.post('/ativos/99/editar',{'responsavel':'Ana','setor':'Rede'}).data)
        self.post('/ativos/1/editar',{'responsavel':'Bia','setor':'Operações'})
        self.assertEqual(self.carregar().obter_por_id(1).responsavel,'Bia')
        self.assertEqual(len(self.carregar().buscar('ALF')),1)
        self.assertEqual(self.carregar().buscar('1')[0].hostname,'Alfa')
        self.post('/ativos/1/remover',{})
        self.assertEqual(self.carregar().obter_por_id(2).dependencias,{})
        self.assertIn('Ativo não encontrado'.encode(),self.post('/ativos/1/remover',{}).data)

    def test_remocao_no_inventario_limpa_dependencias_no_terminal(self):
        self.cadastrar(1, 'Alfa')
        self.cadastrar(2, 'Bravo')
        self.post('/ativos/2/dependencias', {'destino': 1, 'peso': '0.5'})
        inventario = self.carregar()
        self.assertTrue(inventario.remover(1))
        self.assertEqual(self.carregar().obter_por_id(2).dependencias, {})
        self.assertIsNone(calcular_riscos(self.carregar().ativos.values())[1])

    def test_escapamento_de_html(self):
        self.cadastrar(1,'<script>alert(1)</script>')
        resposta=self.cliente.get('/')
        self.assertNotIn(b'<script>alert(1)</script>',resposta.data)
        self.assertIn(b'&lt;script&gt;',resposta.data)


if __name__ == '__main__':
    unittest.main()
