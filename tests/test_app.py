import json
import os
import tempfile
import unittest

import app as web
from inventario import Inventario
from models.models import TipoAtivo
from repository.storage import RepositorioJSON
from risco import calcular_riscos


class TesteInventarioWeb(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.caminho_anterior = web.CAMINHO
        web.CAMINHO = os.path.join(self.pasta.name, "dados.json")
        web.app.config.update(TESTING=True)
        self.cliente = web.app.test_client()

    def tearDown(self):
        web.CAMINHO = self.caminho_anterior
        self.pasta.cleanup()

    def cadastrar(self, id, nome):
        return self.cliente.post('/ativos', data={'id': id, 'hostname': nome, 'responsavel': 'Ana', 'setor': 'Operações', 'tipo': 1}, follow_redirects=True)

    def test_fluxo_e_persistencia(self):
        self.assertEqual(self.cliente.get('/').status_code, 200)
        self.cadastrar(1, 'Alfa')
        self.cadastrar(2, 'Bravo')
        resposta = self.cadastrar(1, 'Duplicado')
        self.assertIn('Já existe'.encode(), resposta.data)
        self.cliente.post('/ativos/1/vulnerabilidades', data={'descricao':'Falha', 'severidade':'Alta', 'status':'Aberta'})
        self.cliente.post('/ativos/2/dependencias', data={'destino':1, 'peso':'0.5'})
        inventario = Inventario(RepositorioJSON(web.CAMINHO))
        riscos, erro = calcular_riscos(inventario.ativos.values())
        self.assertIsNone(erro)
        self.assertAlmostEqual(riscos[1]['proprio'], 8)
        self.assertAlmostEqual(riscos[2]['efetivo'], 4)
        self.assertEqual(inventario.obter_por_id(2).dependencias['1'], 0.5)
        with open(web.CAMINHO, encoding='utf-8') as arquivo:
            self.assertIsInstance(json.load(arquivo), list)
        resposta = self.cliente.post('/ativos/2/dependencias', data={'destino':1, 'peso':'1'}, follow_redirects=True)
        self.assertIn('menor que 1'.encode(), resposta.data)
        self.cliente.post('/ativos/2/editar', data={'responsavel':'Bia', 'setor':'Rede'})
        self.assertIn(b'Bia', self.cliente.get('/?busca=Bravo').data)
        self.cliente.post('/ativos/1/remover')
        self.assertEqual(Inventario(RepositorioJSON(web.CAMINHO)).obter_por_id(2).dependencias, {})

    def test_destaque_considera_todo_inventario(self):
        self.cadastrar(1, 'Alfa')
        self.cadastrar(2, 'Bravo')
        self.cliente.post('/ativos/2/vulnerabilidades', data={
            'descricao': 'Falha', 'severidade': 'Alta', 'status': 'Aberta'
        })
        resposta = self.cliente.get('/?busca=Alfa')
        self.assertIn('MAIOR RISCO EFETIVO'.encode(), resposta.data)
        self.assertIn('Bravo'.encode(), resposta.data)
        self.assertIn('8.00'.encode(), resposta.data)

    def test_sistema_singular(self):
        inventario = Inventario(RepositorioJSON(web.CAMINHO))
        for i in (1, 2, 3):
            inventario.cadastrar(i, str(i), 'Ana', 'Setor', TipoAtivo.NOTEBOOK)
        for i, ativo in inventario.ativos.items():
            ativo.dependencias = {str(j): 0.5 for j in (1, 2, 3) if i != j}
        resultado, erro = calcular_riscos(inventario.ativos.values())
        self.assertEqual(resultado, {})
        self.assertIn('invertível', erro)


if __name__ == '__main__':
    unittest.main()
