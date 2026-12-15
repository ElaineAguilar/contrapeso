"""Operações sobre tarefas: filtrar, concluir e reabrir.

Ao concluir uma tarefa, o esforço dela passa para o histórico da pessoa
(esforco_acumulado). É assim que o Contrapeso «tem memória»: a distribuição
seguinte já tem em conta quem fez o quê.
"""
from datetime import date

from algoritmo import calcular_esforco

ESTADOS = ('todas', 'abertas', 'concluidas')


def filtrar_tarefas(tarefas, estado='todas', competencia='', pesquisa='',
                    so_invisivel=False, so_oportunidade=False):
    """Devolve as tarefas que cumprem TODOS os filtros indicados."""
    if estado not in ESTADOS:
        estado = 'todas'
    competencia = competencia.strip().casefold()
    pesquisa = pesquisa.strip().casefold()
    resultado = []
    for t in tarefas:
        concluida = bool(t.get('concluida'))
        if estado == 'abertas' and concluida:
            continue
        if estado == 'concluidas' and not concluida:
            continue
        if competencia and t['competencia'].casefold() != competencia:
            continue
        if pesquisa and pesquisa not in t['nome'].casefold():
            continue
        if so_invisivel and not t.get('invisivel'):
            continue
        if so_oportunidade and not t.get('oportunidade'):
            continue
        resultado.append(t)
    return resultado


def _procurar(itens, id_):
    for item in itens:
        if item['id'] == id_:
            return item
    return None


def concluir_tarefa(dados, id_tarefa, id_pessoa, hoje=None, duracao_real=None):
    """Marca a tarefa como concluída e regista o esforço na pessoa que a fez."""
    tarefa = _procurar(dados['tarefas'], id_tarefa)
    pessoa = _procurar(dados['pessoas'], id_pessoa)
    if tarefa is None:
        raise ValueError('Tarefa inexistente.')
    if pessoa is None:
        raise ValueError('Pessoa inexistente.')
    if tarefa.get('concluida'):
        raise ValueError('A tarefa já está concluída.')
    esforco = calcular_esforco({**tarefa, "duracao": duracao_real if duracao_real is not None else tarefa["duracao"]})
    if duracao_real is not None: tarefa["duracao_real"] = duracao_real
    tarefa.update(concluida=True, concluida_por=id_pessoa,
                  concluida_em=(hoje or date.today()).isoformat(), esforco_registado=esforco)
    pessoa['esforco_acumulado'] = round(pessoa['esforco_acumulado'] + esforco, 2)


def reabrir_tarefa(dados, id_tarefa):
    """Desfaz a conclusão e retira da pessoa o esforço que tinha sido registado."""
    tarefa = _procurar(dados['tarefas'], id_tarefa)
    if tarefa is None:
        raise ValueError('Tarefa inexistente.')
    if not tarefa.get('concluida'):
        raise ValueError('A tarefa não está concluída.')
    pessoa = _procurar(dados['pessoas'], tarefa.get('concluida_por'))
    if pessoa is not None:  # a pessoa pode ter sido eliminada entretanto
        pessoa['esforco_acumulado'] = max(
            0, round(pessoa['esforco_acumulado'] - tarefa.get('esforco_registado', 0), 2))
    for campo in ('concluida_por', 'concluida_em', 'esforco_registado', 'duracao_real'):
        tarefa.pop(campo, None)
    tarefa['concluida'] = False
