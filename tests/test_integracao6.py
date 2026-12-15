import unittest
from unittest.mock import patch
import inteligencia as ai
import tarefas
import armazenamento
class TesteCiclo(unittest.TestCase):
    def test_aprender_e_reabrir(self):
        d=armazenamento._ler(armazenamento.PASTA/'exemplo.json')
        t=d['tarefas'][0]
        tarefas.concluir_tarefa(d,t['id'],d['pessoas'][0]['id'],duracao_real=4.5)
        self.assertEqual(ai.exemplos_reais(d)[0]['horas'],4.5)
        self.assertEqual(ai.estimar(t,d)['reais'],1)
        tarefas.reabrir_tarefa(d,t['id'])
        self.assertEqual(ai.exemplos_reais(d),[])
    def test_cinco_reais(self):
        t=dict(complexidade=3,responsabilidade=3,invisivel=False,concluida=True,duracao_real=9)
        self.assertEqual(ai.estimar(t,{'tarefas':[t]*5})['previsao'],9)
    def test_urgentemente(self):
        self.assertEqual(ai.classificar('campanha urgentemente')['prioridade'],5)
