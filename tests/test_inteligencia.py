import unittest,json
from pathlib import Path
import inteligencia as i
class TestIA(unittest.TestCase):
    def test_ml(self):
        a=i.avaliar(i.historico_demo()); self.assertLess(a['mae'],a['baseline'])
    def test_nlp(self): self.assertEqual(i.classificar('organizar reunião urgente')['competencia'],'organização')
    def test_desconhecido(self): self.assertEqual(i.classificar('xyz')['competencia'],'por confirmar')
    def test_rag(self): self.assertEqual(i.recuperar('trabalho invisível')[0][1],'voluntariado.txt')
    def test_rl(self):
        d=json.loads((i.ROOT/'dados/exemplo.json').read_text()); r=i.laboratorio(d['pessoas'],d['tarefas']); self.assertGreater(r['final'][0],r['inicial'][0]); self.assertEqual(len(r['curva']),10)
