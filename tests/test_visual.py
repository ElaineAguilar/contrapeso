import unittest
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from algoritmo import capacidade_coletiva, indicadores
from otimizador import otimizar
import json
class Visual(unittest.TestCase):
 def test_paginas(self):
  env=Environment(loader=FileSystemLoader('templates'))
  env.filters['pt']=lambda v:str(v)
  env.globals.update(url_for=lambda *a,**k:'#',get_flashed_messages=lambda:[])
  d=json.loads(Path('dados/exemplo.json').read_text())
  for data in [d,dict(pessoas=[],tarefas=[])]:
   r=otimizar(data['pessoas'],data['tarefas']); cap=capacidade_coletiva(data['pessoas'],data['tarefas']); data['planos']=[dict(semana=s,estrategia='equidade',resultado=r) for s in ['2026-12-14','2026-12-21']]
   for page in ['visao','pessoas','tarefas','distribuicao','historico']:
    with self.subTest(page=page):
     html=env.get_template('paginas/'+page+'.html').render(d=data,r=r,ir=indicadores(r),cap=cap,margem=10,estrategia='equidade',pagina=page,titulos={},criticas=[],visiveis=data['tarefas'],filtros={},competencias=[],nomes={})
     self.assertIn('Contrapeso',html)
