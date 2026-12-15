import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

import armazenamento
from tarefas import concluir_tarefa, filtrar_tarefas, reabrir_tarefa
from validacao import ler_pessoa, ler_tarefa, numero, texto


def base():
    return {
        'pessoas': [dict(id=1, nome='Ana', disponibilidade=10, competencias=['a'], esforco_acumulado=1.0)],
        'tarefas': [
            dict(id=1, nome='Campanha', duracao=2, complexidade=1, responsabilidade=1, prioridade=3,
                 competencia='comunicação', invisivel=False, oportunidade=True),
            dict(id=2, nome='Reunião', duracao=1, complexidade=1, responsabilidade=1, prioridade=3,
                 competencia='organização', invisivel=True, oportunidade=False, concluida=True),
        ],
    }


class TesteFiltros(unittest.TestCase):
    def setUp(self):
        self.ts = base()['tarefas']

    def nomes(self, **filtros):
        return [t['nome'] for t in filtrar_tarefas(self.ts, **filtros)]

    def test_por_estado(self):
        self.assertEqual(self.nomes(estado='abertas'), ['Campanha'])
        self.assertEqual(self.nomes(estado='concluidas'), ['Reunião'])
        self.assertEqual(len(self.nomes()), 2)

    def test_por_competencia_e_pesquisa(self):
        self.assertEqual(self.nomes(competencia='Comunicação'), ['Campanha'])
        self.assertEqual(self.nomes(pesquisa='reun'), ['Reunião'])

    def test_marcadores_e_combinacao(self):
        self.assertEqual(self.nomes(so_invisivel=True), ['Reunião'])
        self.assertEqual(self.nomes(so_oportunidade=True), ['Campanha'])
        self.assertEqual(self.nomes(estado='abertas', so_invisivel=True), [])

    def test_estado_invalido_equivale_a_todas(self):
        self.assertEqual(len(self.nomes(estado='???')), 2)


class TesteConclusao(unittest.TestCase):
    def test_concluir_regista_esforco_na_pessoa(self):
        d = base()
        concluir_tarefa(d, 1, 1, hoje=date(2026, 12, 15))
        t = d['tarefas'][0]
        self.assertTrue(t['concluida'])
        self.assertEqual((t['concluida_por'], t['concluida_em']), (1, '2026-12-15'))
        self.assertAlmostEqual(d['pessoas'][0]['esforco_acumulado'], 3.0)  # 1,0 + 2,0

    def test_reabrir_desfaz_exatamente(self):
        d = base()
        concluir_tarefa(d, 1, 1)
        reabrir_tarefa(d, 1)
        self.assertAlmostEqual(d['pessoas'][0]['esforco_acumulado'], 1.0)
        self.assertFalse(d['tarefas'][0]['concluida'])
        self.assertNotIn('concluida_por', d['tarefas'][0])

    def test_erros(self):
        d = base()
        with self.assertRaises(ValueError):
            concluir_tarefa(d, 99, 1)   # tarefa inexistente
        with self.assertRaises(ValueError):
            concluir_tarefa(d, 1, 99)   # pessoa inexistente
        with self.assertRaises(ValueError):
            concluir_tarefa(d, 2, 1)    # já concluída
        with self.assertRaises(ValueError):
            reabrir_tarefa(d, 1)        # ainda não concluída

    def test_reabrir_com_pessoa_eliminada_nao_falha(self):
        d = base()
        concluir_tarefa(d, 1, 1)
        d['pessoas'] = []
        reabrir_tarefa(d, 1)
        self.assertFalse(d['tarefas'][0]['concluida'])


class TesteValidacao(unittest.TestCase):
    def test_numero_valido_e_invalido(self):
        self.assertEqual(numero({'x': '2.5'}, 'x', 0, 5), 2.5)
        for mau in ('abc', '', 'nan', 'inf', '-1', '99'):
            with self.assertRaises(ValueError, msg=mau):
                numero({'x': mau}, 'x', 0, 5)
        with self.assertRaises(ValueError):
            numero({}, 'x', 0, 5)  # campo em falta

    def test_texto(self):
        self.assertEqual(texto({'t': '  Ana '}, 't'), 'Ana')
        with self.assertRaises(ValueError):
            texto({'t': '   '}, 't')
        with self.assertRaises(ValueError):
            texto({'t': 'x' * 151}, 't')

    def test_ler_pessoa(self):
        p = ler_pessoa({'nome': 'Ana', 'disponibilidade': '8', 'esforco_acumulado': '0',
                        'competencias': 'Redes, redes , TECNOLOGIA'})
        self.assertEqual(p['competencias'], ['redes', 'tecnologia'])  # sem duplicados, em minúsculas
        with self.assertRaises(ValueError):
            ler_pessoa({'nome': 'Ana', 'disponibilidade': '8', 'esforco_acumulado': '0', 'competencias': ' , '})

    def test_ler_tarefa(self):
        t = ler_tarefa({'nome': 'T', 'duracao': '2', 'complexidade': '3', 'responsabilidade': '3',
                        'prioridade': '3', 'competencia': 'Redes', 'invisivel': 'on'})
        self.assertEqual((t['competencia'], t['invisivel'], t['oportunidade']), ('redes', True, False))


class TesteArmazenamento(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original = armazenamento.LOCAL
        armazenamento.LOCAL = Path(self.tmp.name) / 'contrapeso.json'

    def tearDown(self):
        armazenamento.LOCAL = self.original
        self.tmp.cleanup()

    def test_sem_ficheiro_usa_exemplo(self):
        self.assertEqual(len(armazenamento.carregar_dados()['pessoas']), 3)

    def test_guardar_e_carregar(self):
        d = base()
        armazenamento.guardar_dados(d)
        self.assertEqual(armazenamento.carregar_dados(), d)

    def test_json_corrompido_volta_ao_exemplo(self):
        armazenamento.LOCAL.write_text('{partido', encoding='utf-8')
        with self.assertRaises(RuntimeError): armazenamento.carregar_dados()

    def test_estrutura_invalida_volta_ao_exemplo(self):
        armazenamento.LOCAL.write_text(json.dumps({'pessoas': [{'id': 1}], 'tarefas': []}), encoding='utf-8')
        with self.assertRaises(RuntimeError): armazenamento.carregar_dados()

    def test_repor_cenario(self):
        armazenamento.repor_cenario('associacao')
        self.assertEqual(len(armazenamento.carregar_dados()['pessoas']), 5)
        with self.assertRaises(ValueError):
            armazenamento.repor_cenario('nao-existe')


if __name__ == '__main__':
    unittest.main()
