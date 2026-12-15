"""Algoritmo de distribuição de tarefas do Contrapeso.

Funções puras: recebem listas de pessoas e tarefas (dicionários) e devolvem
resultados, sem ler nem escrever ficheiros. Isto torna-as fáceis de testar.

Todos os pesos são EXPERIMENTAIS: não têm validação científica.
"""

# Parâmetros do modelo (constantes, para se perceber logo o que se pode afinar)
MARGEM_IMPREVISTOS = 0.10    # 10 % da disponibilidade fica reservada a imprevistos
PESO_COMPLEXIDADE = 0.15     # cada ponto de complexidade acima de 1 soma 15 % ao esforço
PESO_RESPONSABILIDADE = 0.10  # cada ponto de responsabilidade acima de 1 soma 10 %
PESO_INVISIVEL = 0.25        # penaliza quem já acumulou trabalho invisível
PESO_OPORTUNIDADE = 0.15     # penaliza quem já recebeu oportunidades de desenvolvimento

MODOS = ('equidade', 'convencional')


def calcular_esforco(tarefa):
    """Esforço = duração x (1 + 0,15 x (complexidade-1) + 0,10 x (responsabilidade-1))."""
    fator = (1
             + PESO_COMPLEXIDADE * (tarefa['complexidade'] - 1)
             + PESO_RESPONSABILIDADE * (tarefa['responsabilidade'] - 1))
    return round(tarefa['duracao'] * fator, 2)


def limite_horas(pessoa, margem=MARGEM_IMPREVISTOS):
    """Horas que se podem planear para a pessoa (disponibilidade menos a margem)."""
    return pessoa['disponibilidade'] * (1 - margem)


def tem_competencia(pessoa, tarefa):
    """Compara competências sem distinguir maiúsculas de minúsculas."""
    necessaria = tarefa['competencia'].casefold()
    return necessaria in (c.casefold() for c in pessoa['competencias'])


def tarefas_abertas(tarefas):
    """Tarefas ainda não concluídas (as concluídas não entram na distribuição)."""
    return [t for t in tarefas if not t.get('concluida')]


def _pontuacao(modo, pessoa, tarefa, estado):
    """Pontuação de um candidato: menor é melhor."""
    i = pessoa['id']
    if modo == 'convencional':
        # Referência simples: quem tem menos horas atribuídas fica com a tarefa.
        return estado['horas'][i]
    cap = pessoa['disponibilidade']
    pontos = (estado['carga'][i] + calcular_esforco(tarefa)) / cap  # carga relativa
    if tarefa.get('invisivel'):
        pontos += PESO_INVISIVEL * estado['invisivel'][i] / cap
    if tarefa.get('oportunidade'):
        pontos += PESO_OPORTUNIDADE * estado['oportunidades'][i]
    return pontos


def distribuir_tarefas(pessoas, tarefas, modo='equidade', margem=MARGEM_IMPREVISTOS):
    """Distribui as tarefas abertas pelas pessoas (algoritmo guloso).

    1. Ordena as tarefas por prioridade (maior primeiro).
    2. Para cada tarefa, filtra as pessoas ELEGÍVEIS: têm a competência e
       ainda cabem nas horas planeáveis (disponibilidade menos margem).
    3. Escolhe a elegível com MENOR pontuação (ver _pontuacao).
    4. Sem elegíveis, a tarefa fica em 'sem_atribuicao'.

    Não garante o ótimo global; sugere, não decide.
    """
    if modo not in MODOS:
        raise ValueError(f'Modo desconhecido: {modo}')

    ids = [p['id'] for p in pessoas]
    estado = {
        'horas': dict.fromkeys(ids, 0),
        'carga': {p['id']: p['esforco_acumulado'] for p in pessoas},  # histórico + novo
        'invisivel': dict.fromkeys(ids, 0),
        'oportunidades': dict.fromkeys(ids, 0),
    }
    atribuicoes, sem_atribuicao = [], []

    for tarefa in sorted(tarefas_abertas(tarefas), key=lambda t: -t['prioridade']):
        elegiveis = [
            p for p in pessoas
            if p['disponibilidade'] > 0
            and tem_competencia(p, tarefa)
            and estado['horas'][p['id']] + tarefa['duracao'] <= limite_horas(p, margem) + 1e-9
        ]
        if not elegiveis:
            sem_atribuicao.append(tarefa)
            continue

        ordenados = sorted(elegiveis, key=lambda p: (_pontuacao(modo, p, tarefa, estado), p['id']))
        escolhida = ordenados[0]
        esforco = calcular_esforco(tarefa)

        atribuicoes.append({
            'tarefa_id': tarefa['id'],
            'tarefa': tarefa['nome'],
            'pessoa_id': escolhida['id'],
            'pessoa': escolhida['nome'],
            'duracao': tarefa['duracao'],
            'esforco': esforco,
            'invisivel': bool(tarefa.get('invisivel')),
            'oportunidade': bool(tarefa.get('oportunidade')),
            'motivo': ('Menor pontuação de carga relativa, histórico e distribuição de oportunidades.'
                       if modo == 'equidade' else 'Menor número de horas atribuídas.'),
            'candidatos': '; '.join(
                f"{p['nome']}: {_pontuacao(modo, p, tarefa, estado):.2f}" for p in ordenados),
        })

        i = escolhida['id']
        estado['horas'][i] += tarefa['duracao']
        estado['carga'][i] += esforco
        if tarefa.get('invisivel'):
            estado['invisivel'][i] += esforco
        if tarefa.get('oportunidade'):
            estado['oportunidades'][i] += 1

    resumo = [{
        'nome': p['nome'],
        'disponibilidade': p['disponibilidade'],
        'limite': round(limite_horas(p, margem), 2),
        'horas': estado['horas'][p['id']],
        'esforco': round(estado['carga'][p['id']], 2),
        'invisivel': round(estado['invisivel'][p['id']], 2),
        'oportunidades': estado['oportunidades'][p['id']],
        'ocupacao': (round(100 * estado['horas'][p['id']] / p['disponibilidade'], 1)
                     if p['disponibilidade'] else 0),
    } for p in pessoas]

    return {'distribuicao': atribuicoes, 'pendentes': sem_atribuicao, 'resumo': resumo}


def indicadores(resultado):
    """Indicadores simples sobre uma distribuição (pessoas sem disponibilidade ficam de fora)."""
    cargas = [p['esforco'] / p['disponibilidade']
              for p in resultado['resumo'] if p['disponibilidade'] > 0]
    return {
        'amplitude': round(max(cargas) - min(cargas), 2) if cargas else 0,
        'horas': sum(p['horas'] for p in resultado['resumo']),
        'invisivel': round(sum(p['invisivel'] for p in resultado['resumo']), 2),
        'oportunidades': sum(p['oportunidades'] for p in resultado['resumo']),
    }


def capacidade_coletiva(pessoas, tarefas, margem=MARGEM_IMPREVISTOS):
    """Compara o trabalho em aberto com a capacidade planeável da equipa.

    É o «algoritmo que sabe dizer não»: se há mais trabalho do que capacidade
    sustentável, diz-se claramente em vez de esconder o problema.
    """
    total = sum(p['disponibilidade'] for p in pessoas)
    planeavel = total * (1 - margem)
    procura = sum(t['duracao'] for t in tarefas_abertas(tarefas))
    deficit = max(0.0, procura - planeavel)
    return {
        'capacidade_total': round(total, 2),
        'capacidade_planeavel': round(planeavel, 2),
        'procura': round(procura, 2),
        'deficit': round(deficit, 2),
        'viavel': deficit == 0,
    }


def dependencias_criticas(pessoas, tarefas, margem=MARGEM_IMPREVISTOS):
    """Nomes das tarefas abertas que apenas UMA pessoa consegue fazer."""
    criticas = []
    for tarefa in tarefas_abertas(tarefas):
        capazes = [p for p in pessoas
                   if tem_competencia(p, tarefa) and limite_horas(p, margem) >= tarefa['duracao']]
        if len(capazes) == 1:
            criticas.append(tarefa['nome'])
    return criticas
