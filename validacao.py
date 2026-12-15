"""Validação dos dados dos formulários.

Qualquer valor inválido levanta ValueError com uma mensagem em português,
que a aplicação mostra ao utilizador (em vez de «rebentar»).
"""
import math


def numero(form, campo, minimo, maximo):
    """Lê um número finito dentro de [minimo, maximo]."""
    try:
        valor = float(form[campo])
    except (KeyError, TypeError, ValueError):
        raise ValueError(f'Valor numérico inválido em «{campo}».') from None
    if not math.isfinite(valor) or not minimo <= valor <= maximo:
        raise ValueError(f'«{campo}» deve estar entre {minimo:g} e {maximo:g}.')
    return valor


def texto(form, campo, maximo=150):
    """Lê um texto não vazio, sem espaços nas pontas e com limite de tamanho."""
    valor = str(form.get(campo, '')).strip()
    if not valor:
        raise ValueError(f'«{campo}» não pode estar vazio.')
    if len(valor) > maximo:
        raise ValueError(f'«{campo}» tem mais de {maximo} caracteres.')
    return valor


def ler_pessoa(form):
    """Constrói o dicionário de uma pessoa a partir do formulário (sem o id)."""
    competencias = list(dict.fromkeys(
        c.strip().casefold() for c in texto(form, 'competencias').split(',') if c.strip()))
    if not competencias:
        raise ValueError('Indica pelo menos uma competência.')
    return {
        'nome': texto(form, 'nome'),
        'disponibilidade': numero(form, 'disponibilidade', 0, 168),
        'esforco_acumulado': numero(form, 'esforco_acumulado', 0, 10000),
        'competencias': competencias,
    }


def ler_tarefa(form):
    """Constrói o dicionário de uma tarefa a partir do formulário (sem o id)."""
    return {
        'nome': texto(form, 'nome'),
        'duracao': numero(form, 'duracao', 0.25, 168),
        'complexidade': numero(form, 'complexidade', 1, 5),
        'responsabilidade': numero(form, 'responsabilidade', 1, 5),
        'prioridade': numero(form, 'prioridade', 1, 5),
        'competencia': texto(form, 'competencia').casefold(),
        'invisivel': 'invisivel' in form,
        'oportunidade': 'oportunidade' in form,
    }
