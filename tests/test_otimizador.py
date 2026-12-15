import unittest
from otimizador import otimizar
from algoritmo import distribuir_tarefas

class TesteOtimizador(unittest.TestCase):
    def setUp(self):
        self.p=[dict(id=1,nome='Ana',disponibilidade=10,competencias=['geral','especial'],esforco_acumulado=0),dict(id=2,nome='Pedro',disponibilidade=10,competencias=['geral'],esforco_acumulado=0)]
        self.t=[dict(id=i,nome=c,competencia=c,duracao=9,complexidade=1,responsabilidade=1,prioridade=3) for i,c in enumerate(['geral','especial'],1)]
    def test_contraexemplo(self):
        self.assertEqual(len(distribuir_tarefas(self.p,self.t)['pendentes']),1)
        r=otimizar(self.p,self.t); self.assertTrue(r['exato']); self.assertFalse(r['pendentes']); self.assertEqual(r['distribuicao'][0]['pessoa'],'Ana')
    def test_limite(self):
        self.assertFalse(otimizar(self.p,self.t,limite=1)['exato'])
    def test_sem_pessoas(self):
        self.assertEqual(len(otimizar([],self.t)['pendentes']),2)
    def test_estrategias(self):
        for e in ('eficiencia','equidade','sustentabilidade'):
            r=otimizar(self.p,self.t,estrategia=e); self.assertFalse(r['pendentes']); self.assertTrue(all(p['horas']<=p['limite'] for p in r['resumo']))
