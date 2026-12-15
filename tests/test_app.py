import tempfile
import unittest
from pathlib import Path

import armazenamento
from app import app

PESSOA_OK = {'id': '0', 'nome': 'Rita', 'disponibilidade': '6', 'esforco_acumulado': '0', 'competencias': 'redes'}
TAREFA_OK = {'id': '0', 'nome': 'Post', 'duracao': '1', 'complexidade': '2', 'responsabilidade': '2',
             'prioridade': '3', 'competencia': 'redes'}


class TesteApp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original = armazenamento.LOCAL
        armazenamento.LOCAL = Path(self.tmp.name) / 'contrapeso.json'
        app.config['TESTING'] = True
        self.c = app.test_client()

    def tearDown(self):
        armazenamento.LOCAL = self.original
        self.tmp.cleanup()

    def dados(self):
        return armazenamento.carregar_dados()

    def test_todas_as_paginas_abrem(self):
        for pagina in ('visao', 'pessoas', 'tarefas', 'distribuicao', 'simulador', 'resiliencia'):
            self.assertEqual(self.c.get(f'/modulo/{pagina}').status_code, 200, pagina)
        self.assertEqual(self.c.get('/').status_code, 200)

    def test_pagina_invalida_redireciona_e_url_desconhecido_da_404(self):
        self.assertEqual(self.c.get('/modulo/xx').status_code, 302)
        self.assertEqual(self.c.get('/nao-existe').status_code, 404)

    def test_adicionar_pessoa_e_tarefa(self):
        self.c.post('/guardar/pessoas', data=PESSOA_OK)
        self.c.post('/guardar/tarefas', data=TAREFA_OK)
        d = self.dados()
        self.assertEqual((len(d['pessoas']), len(d['tarefas'])), (4, 6))
        self.assertEqual(d['pessoas'][-1]['id'], 4)

    def test_editar_mantem_dados_de_conclusao(self):
        self.c.post('/tarefas/1/concluir', data={'pessoa_id': '1', 'origem': 'tarefas'})
        self.c.post('/guardar/tarefas', data={**TAREFA_OK, 'id': '1', 'nome': 'Renomeada'})
        t = self.dados()['tarefas'][0]
        self.assertNotEqual(t['nome'], 'Renomeada')
        self.assertTrue(t['concluida'])

    def test_input_invalido_nao_altera_nem_rebenta(self):
        r = self.c.post('/guardar/pessoas', data={**PESSOA_OK, 'disponibilidade': 'abc'}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        self.assertIn('Dados inválidos', r.get_data(as_text=True))
        self.assertEqual(len(self.dados()['pessoas']), 3)
        for mau in ({'nome': ''}, {'disponibilidade': 'nan'}, {'id': 'x'}, {'id': '999'}):
            self.assertEqual(self.c.post('/guardar/pessoas', data={**PESSOA_OK, **mau}).status_code, 302)
        self.assertEqual(len(self.dados()['pessoas']), 3)

    def test_tipo_invalido(self):
        self.assertEqual(self.c.post('/guardar/xpto', data=PESSOA_OK).status_code, 302)
        self.assertEqual(self.c.post('/eliminar/xpto/1').status_code, 302)

    def test_eliminar(self):
        self.c.post('/eliminar/tarefas/1')
        self.assertEqual(len(self.dados()['tarefas']), 4)
        r = self.c.post('/eliminar/tarefas/999', follow_redirects=True)
        self.assertIn('inexistente', r.get_data(as_text=True))

    def test_concluir_e_reabrir(self):
        antes = self.dados()['pessoas'][0]['esforco_acumulado']
        self.c.post('/tarefas/1/concluir', data={'pessoa_id': '1', 'origem': 'distribuicao'})
        d = self.dados()
        self.assertTrue(d['tarefas'][0]['concluida'])
        self.assertGreater(d['pessoas'][0]['esforco_acumulado'], antes)
        self.c.post('/tarefas/1/reabrir', data={'origem': 'tarefas'})
        d = self.dados()
        self.assertFalse(d['tarefas'][0]['concluida'])
        self.assertAlmostEqual(d['pessoas'][0]['esforco_acumulado'], antes)

    def test_concluir_com_dados_maus_nao_rebenta(self):
        for dados in ({'pessoa_id': 'abc'}, {'pessoa_id': '999'}, {}):
            self.assertEqual(self.c.post('/tarefas/1/concluir', data=dados).status_code, 302)
        self.assertEqual(self.c.post('/tarefas/999/concluir', data={'pessoa_id': '1'}).status_code, 302)
        self.assertFalse(self.dados()['tarefas'][0].get('concluida'))

    def test_filtro_na_pagina_de_tarefas(self):
        html = self.c.get('/modulo/tarefas?estado=abertas&q=campanha').get_data(as_text=True)
        self.assertIn('Tarefas (1 de 5)', html)

    def test_cenario_associacao_mostra_deficit(self):
        self.c.post('/cenario/associacao')
        html = self.c.get('/').get_data(as_text=True)
        self.assertIn('Distribuição sustentável inviável', html)
        self.assertIn('Faltam 6.0 h', html)

    def test_simulacao_de_ausencia_nao_altera_dados(self):
        antes = self.dados()
        self.assertEqual(self.c.get('/modulo/resiliencia?ausente=1').status_code, 200)
        self.assertEqual(self.dados(), antes)


if __name__ == '__main__':
    unittest.main()
