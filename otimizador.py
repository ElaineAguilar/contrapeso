"""Pesquisa combinatória limitada; não usa modelos de IA nem serviços externos."""
from algoritmo import calcular_esforco, limite_horas, tem_competencia, tarefas_abertas


def otimizar(pessoas, tarefas, margem=.1, estrategia='equidade', limite=40000):
    if estrategia not in ('eficiencia','equidade','sustentabilidade') or not 0 <= margem <= .5:
        raise ValueError('Parâmetros inválidos.')
    ts = tarefas_abertas(tarefas)
    ps = sorted(pessoas, key=lambda p:p['id'])
    eleg = {t['id']:[i for i,p in enumerate(ps) if p['disponibilidade']>0 and tem_competencia(p,t) and t['duracao']<=limite_horas(p,margem)+1e-9] for t in ts}
    ts.sort(key=lambda t:(-t['prioridade'],len(eleg[t['id']]),-t['duracao'],t['id']))
    n=len(ps); horas=[0.]*n; carga=[p['esforco_acumulado'] for p in ps]; inv=[0.]*n; op=[0]*n
    melhor=None; escolha=[]; melhor_escolha=[]; nos=0; cortado=False
    def amplitude(v):
        x=[v[i]/p['disponibilidade'] for i,p in enumerate(ps) if p['disponibilidade']>0]
        return max(x)-min(x) if x else 0
    def avaliar(prior, quantidade, tempo):
        a=amplitude(carga); b=amplitude(inv); c=amplitude(op)
        secundario={'eficiencia':(tempo,-a), 'equidade':(-a,-b,-c,tempo), 'sustentabilidade':(-a-.5*b-.5*c,-a,tempo)}[estrategia]
        return (prior,quantidade,*secundario)
    # Uma solução inicial válida garante resultado mesmo quando o limite é atingido.
    melhor=avaliar(0,0,0); melhor_escolha=[None]*len(ts)
    restante=[0]*(len(ts)+1)
    for k in range(len(ts)-1,-1,-1): restante[k]=restante[k+1]+ts[k]['prioridade']
    def visitar(k,prior,q,tempo):
        nonlocal melhor,melhor_escolha,nos,cortado
        if nos>=limite: cortado=True; return
        nos+=1
        if prior+restante[k]<melhor[0]: return
        if k==len(ts):
            valor=avaliar(prior,q,tempo)
            if valor>melhor: melhor=valor; melhor_escolha=escolha.copy()
            return
        t=ts[k]; h=t['duracao']; e=calcular_esforco(t); v=e if t.get('invisivel') else 0; o=int(bool(t.get('oportunidade')))
        for i in sorted(eleg[t['id']],key=lambda i:(carga[i]/ps[i]['disponibilidade'],ps[i]['id'])):
            if horas[i]+h>limite_horas(ps[i],margem)+1e-9: continue
            horas[i]+=h; carga[i]+=e; inv[i]+=v; op[i]+=o; escolha.append(i)
            visitar(k+1,prior+t['prioridade'],q+1,tempo+h)
            escolha.pop(); horas[i]-=h; carga[i]-=e; inv[i]-=v; op[i]-=o
        escolha.append(None); visitar(k+1,prior,q,tempo); escolha.pop()
    if len(ts)<=60: visitar(0,0,0,0)
    else:
        # Limite explícito de profundidade: referência viável, sem prova de ótimo.
        from algoritmo import distribuir_tarefas
        r=distribuir_tarefas(ps,ts,margem=margem); r.update(exato=False,nos=0,estrategia=estrategia); return r
    atribuicoes=[]; pendentes=[]
    for t,i in zip(ts,melhor_escolha):
        if i is None: pendentes.append(t); continue
        p=ps[i]; e=calcular_esforco(t); horas[i]+=t['duracao']; carga[i]+=e; inv[i]+=e if t.get('invisivel') else 0; op[i]+=int(bool(t.get('oportunidade')))
        atribuicoes.append(dict(tarefa_id=t['id'],tarefa=t['nome'],pessoa_id=p['id'],pessoa=p['nome'],duracao=t['duracao'],esforco=e,invisivel=bool(t.get('invisivel')),oportunidade=bool(t.get('oportunidade')),motivo='Escolha no plano global: prioridade, capacidade e objetivo selecionado.',candidatos=', '.join(ps[j]['nome'] for j in eleg[t['id']])))
    resumo=[dict(nome=p['nome'],disponibilidade=p['disponibilidade'],limite=round(limite_horas(p,margem),2),horas=round(horas[i],4),esforco=round(carga[i],2),invisivel=round(inv[i],2),oportunidades=op[i],ocupacao=round(100*horas[i]/p['disponibilidade'],1) if p['disponibilidade'] else 0) for i,p in enumerate(ps)]
    return dict(distribuicao=atribuicoes,pendentes=pendentes,resumo=resumo,exato=not cortado,nos=nos,estrategia=estrategia)
