"""Contrapeso — aplicação web (Flask) para distribuir trabalho com equidade.

Este ficheiro só trata de rotas e de ligar as peças:
  algoritmo.py     -> cálculos (distribuição, indicadores, capacidade)
  tarefas.py       -> filtrar, concluir e reabrir tarefas
  validacao.py     -> validar o que vem dos formulários
  armazenamento.py -> ler e gravar o JSON
"""
import os
import csv
import io
from datetime import date
from flask import Response
from otimizador import otimizar
import secrets

from flask import Flask, flash, redirect, render_template, request, url_for

import tarefas as gestor
from algoritmo import (capacidade_coletiva, dependencias_criticas, distribuir_tarefas,
                       indicadores)
from armazenamento import CENARIOS, carregar_dados, guardar_dados, repor_cenario
from validacao import ler_pessoa, ler_tarefa, numero, texto
import inteligencia as ai

app = Flask(__name__)
# Chave para as mensagens flash. Pode ser fixada com a variável CONTRAPESO_SECRET.
app.secret_key = os.environ.get('CONTRAPESO_SECRET') or secrets.token_hex(32)

TITULOS = {
    'visao': 'O equilíbrio começa aqui.',
    'pessoas': 'Pessoas e competências',
    'tarefas': 'Planeamento de tarefas',
    'distribuicao': 'Distribuição explicável',
    'simulador': 'Comparar estratégias',
    'resiliencia': 'Resiliência da equipa',
    'historico': 'Planos aprovados',
}
@app.template_filter('pt')
def formatar_pt(valor):
    return (f'{valor:.2f}'.rstrip('0').rstrip('.').replace('.', ',') if isinstance(valor,(int,float)) else str(valor))

TIPOS = ('pessoas', 'tarefas')


@app.route('/')
@app.route('/modulo/<pagina>')
def inicio(pagina='visao'):
    if pagina not in TITULOS:
        return redirect(url_for('inicio'))
    d = carregar_dados()
    pessoas, todas_tarefas = d['pessoas'], d['tarefas']

    # Distribuição pelo Contrapeso (equidade) e pela referência simples (horas)
    margem = request.args.get("margem", 10, type=int)
    margem = max(0,min(50,margem))/100
    estrategia = request.args.get("estrategia", "equidade")
    if estrategia not in ("equidade","eficiencia","sustentabilidade"): estrategia="equidade"
    r = otimizar(pessoas, todas_tarefas, margem, estrategia)
    alternativas = {e: otimizar(pessoas,todas_tarefas,margem,e) for e in ("eficiencia","equidade","sustentabilidade")} if pagina=="simulador" else {}
    c = distribuir_tarefas(pessoas, todas_tarefas, modo='convencional', margem=margem)

    # Simulação de ausência (só altera o cálculo, nunca os dados guardados)
    ausente = request.args.get('ausente', type=int)
    restantes = [p for p in pessoas if p['id'] != ausente]
    sim = otimizar(restantes, todas_tarefas,margem,estrategia) if pagina=='resiliencia' else r
    cap_sim = capacidade_coletiva(restantes, todas_tarefas, margem)
    anteriores = {a['tarefa_id']: a for a in r['distribuicao']}
    redistribuidas = [(anteriores.get(a['tarefa_id']), a) for a in sim['distribuicao'] if anteriores.get(a['tarefa_id'], {}).get('pessoa_id') != a['pessoa_id']]

    # Filtros da página de tarefas
    filtros = {
        'estado': request.args.get('estado', 'todas'),
        'competencia': request.args.get('competencia', ''),
        'q': request.args.get('q', ''),
        'invisivel': 'invisivel' in request.args,
        'oportunidade': 'oportunidade' in request.args,
    }
    visiveis = gestor.filtrar_tarefas(
        todas_tarefas, filtros['estado'], filtros['competencia'], filtros['q'],
        filtros['invisivel'], filtros['oportunidade'])

    return render_template(
        f'paginas/{pagina}.html', pagina=pagina, titulos=TITULOS, d=d, r=r, c=c,
        ir=indicadores(r), ic=indicadores(c), sim=sim, ausente=ausente,
        cap_sim=cap_sim, restantes=restantes, redistribuidas=redistribuidas,
        criticas_sim=dependencias_criticas(restantes, todas_tarefas,margem),
        cap=capacidade_coletiva(pessoas, todas_tarefas,margem),
        margem=round(margem*100), estrategia=estrategia, alternativas=alternativas, indicadores=indicadores,
        criticas=dependencias_criticas(pessoas, todas_tarefas,margem),
        nomes={p['id']: p['nome'] for p in pessoas},
        competencias=sorted({t['competencia'] for t in todas_tarefas}),
        visiveis=visiveis, filtros=filtros, cenarios=sorted(CENARIOS))


@app.post('/guardar/<tipo>')
def guardar(tipo):
    """Cria ou edita uma pessoa/tarefa (id=0 significa «novo»)."""
    if tipo not in TIPOS:
        return redirect(url_for('inicio'))
    d = carregar_dados()
    itens = d[tipo]
    try:
        id_ = int(request.form.get('id', 0))
        novo = ler_pessoa(request.form) if tipo == 'pessoas' else ler_tarefa(request.form)
        if id_:
            atual = next((x for x in itens if x['id'] == id_), None)
            if atual is None:
                raise ValueError('Registo inexistente.')
            if tipo=='tarefas' and atual.get('concluida'):
                raise ValueError('Reabre a tarefa antes de editar.')
            atual.update(novo)
        else:
            chave='ultimo_id_'+tipo
            novo['id'] = max(d.get(chave,0), max((x['id'] for x in itens), default=0), max((t.get('concluida_por',0) or 0 for t in d['tarefas']),default=0) if tipo=='pessoas' else 0) + 1
            d[chave]=novo['id']
            itens.append(novo)
        guardar_dados(d)
        flash('Registo guardado.')
    except ValueError as erro:
        flash(f'Dados inválidos: {erro}')
    return redirect(url_for('inicio', pagina=tipo))


@app.post('/eliminar/<tipo>/<int:id_>')
def eliminar(tipo, id_):
    if tipo not in TIPOS:
        return redirect(url_for('inicio'))
    d = carregar_dados()
    if (tipo=='tarefas' and any(t['id']==id_ and t.get('concluida') for t in d['tarefas'])) or (tipo=='pessoas' and any(t.get('concluida_por')==id_ for t in d['tarefas'])):
        flash('Registo ligado ao histórico; reabre a tarefa antes de eliminar.')
        return redirect(url_for('inicio',pagina=tipo))
    d['ultimo_id_'+tipo]=max(d.get('ultimo_id_'+tipo,0),id_)
    antes = len(d[tipo])
    d[tipo] = [x for x in d[tipo] if x['id'] != id_]
    if len(d[tipo]) == antes:
        flash('Registo inexistente.')
    else:
        guardar_dados(d)
        flash('Registo eliminado.')
    return redirect(url_for('inicio', pagina=tipo))


def _voltar():
    """Depois de concluir/reabrir, volta à página de onde o pedido veio."""
    origem = request.form.get('origem')
    return redirect(url_for('inicio', pagina=origem if origem in ('tarefas', 'distribuicao') else 'tarefas'))


@app.post('/tarefas/<int:id_>/concluir')
def concluir(id_):
    d = carregar_dados()
    try:
        real = numero(request.form, 'duracao_real', .25, 168) if request.form.get('duracao_real') else None
        gestor.concluir_tarefa(d, id_, int(request.form.get('pessoa_id', 0)), duracao_real=real)
        guardar_dados(d)
        flash('Tarefa concluída e esforço registado no histórico.')
    except ValueError as erro:
        flash(str(erro))
    return _voltar()


@app.post('/tarefas/<int:id_>/reabrir')
def reabrir(id_):
    d = carregar_dados()
    try:
        gestor.reabrir_tarefa(d, id_)
        guardar_dados(d)
        flash('Tarefa reaberta e esforço retirado do histórico.')
    except ValueError as erro:
        flash(str(erro))
    return _voltar()


@app.post('/cenario/<nome>')
def cenario(nome):
    try:
        repor_cenario(nome)
        flash('Cenário de demonstração carregado.')
    except ValueError as erro:
        flash(str(erro))
    return redirect(url_for('inicio'))


@app.post('/aprovar')
def aprovar():
    d=carregar_dados()
    try:
        semana=date.fromisoformat(request.form['semana'])
        margem=int(request.form.get('margem',10))/100
        estrategia=request.form.get('estrategia','equidade')
        r=otimizar(d['pessoas'],d['tarefas'],margem,estrategia)
        d.setdefault('planos',[]).append(dict(semana=semana.isoformat(),estrategia=estrategia,margem=margem,resultado=r))
        guardar_dados(d); flash('Plano aprovado e guardado como fotografia histórica.')
    except (ValueError,KeyError) as e: flash(str(e))
    return redirect(url_for('inicio',pagina='historico'))

@app.get('/exportar')
def exportar():
    d=carregar_dados(); r=otimizar(d['pessoas'],d['tarefas'])
    f=io.StringIO(); w=csv.writer(f,delimiter=';'); w.writerow(['Tarefa','Pessoa','Horas','Esforço'])
    def seguro(v): return "'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v
    for a in r['distribuicao']: w.writerow([seguro(a['tarefa']),seguro(a['pessoa']),a['duracao'],a['esforco']])
    for t in r['pendentes']: w.writerow([seguro(t['nome']),'Pendente',t['duracao'],''])
    return Response('\ufeff'+f.getvalue(),mimetype='text/csv',headers={'Content-Disposition':'attachment; filename=contrapeso.csv'})

@app.errorhandler(RuntimeError)
def dados_invalidos(e):
    return render_template('paginas/erro.html',pagina='',titulos=TITULOS),503

@app.errorhandler(404)
def nao_encontrado(_erro):
    return render_template('paginas/erro.html', pagina='', titulos=TITULOS), 404


@app.route('/ia', methods=['GET','POST'])
def ia():
    import inteligencia as ai
    resultado=None; erro=None; fontes=[]
    if request.method=='POST':
        try:
            modo=request.form['modo']
            if modo=='ml':
                dados=ai.historico_demo(); t={k:int(request.form[k]) for k in ('complexidade','responsabilidade','invisivel')}
                if not (1<=t['complexidade']<=5 and 1<=t['responsabilidade']<=5 and t['invisivel'] in (0,1)): raise ValueError('Valores inválidos.')
                resultado={**ai.estimar(t,carregar_dados()),'avaliacao':ai.avaliar(dados)}
            elif modo=='nlp': resultado=ai.classificar(request.form['texto'][:2000])
            elif modo=='rag':
                pergunta=texto(request.form,'texto',2000); fontes=ai.recuperar(pergunta)
                resultado=ai.gerar(pergunta + ('\nContexto factual da equipa: '+contexto_equipa(carregar_dados()) if request.form.get('contexto') else ''),fontes) if fontes and request.form.get('gerar') else 'Consulta documental: excertos abaixo. Geração não executada.'
            elif modo=='rl':
                d=carregar_dados(); resultado=ai.laboratorio(d['pessoas'],d['tarefas']); resultado['comparacao']=comparar_rl(d,resultado)
        except (ValueError,KeyError,OSError) as e: erro=str(e)
    return render_template('paginas/ia.html',pagina='ia',titulos={'ia':'Laboratório de inteligência artificial'},resultado=resultado,erro=erro,fontes=fontes)

def contexto_equipa(d):
    r=otimizar(d['pessoas'],d['tarefas'])
    return f"{len(d['pessoas'])} pessoas; {len(r['distribuicao'])} tarefas atribuídas; {len(r['pendentes'])} pendentes; amplitude {indicadores(r)['amplitude']}."

def comparar_rl(d, resultado):
    from algoritmo import tarefas_abertas
    ps=d['pessoas'][:5]; ts=sorted(tarefas_abertas(d['tarefas']),key=lambda t:-t['prioridade'])[:8]
    r=otimizar(ps,ts,.1,'equidade')
    c=distribuir_tarefas(ps,ts,modo='convencional',margem=.1)
    return [{'nome':'Q-Learning','atribuidas':sum(p!='Pendente' for _,p in resultado['final'][1]),'amplitude':resultado['final'][2]}, *[{'nome':n,'atribuidas':len(x['distribuicao']),'amplitude':indicadores(x)['amplitude']} for n,x in [('Otimização',r),('Convencional',c)]]]

@app.post('/assistir-tarefa')
def assistir_tarefa():
    try:
        descricao=texto(request.form,'descricao',150)
        t=ai.classificar(descricao)
        t.update(nome=descricao,complexidade=numero(request.form,'complexidade',1,5),responsabilidade=numero(request.form,'responsabilidade',1,5))
        estimativa=ai.estimar(t,carregar_dados()); t['duracao']=estimativa['previsao']
        return render_template('paginas/assistir.html',pagina='tarefas',titulos=TITULOS,t=t,e=estimativa)
    except ValueError as e:
        flash(str(e)); return redirect(url_for('inicio',pagina='tarefas'))

if __name__ == '__main__':
    app.run(port=5050)
