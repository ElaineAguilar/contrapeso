"""Persistência em ficheiro JSON (dados/contrapeso.json).

Se o ficheiro não existir ou estiver corrompido, usa-se o cenário de exemplo,
para a aplicação nunca falhar ao arrancar.
"""
import json
import logging
import shutil
from validacao import ler_pessoa, ler_tarefa
from pathlib import Path

PASTA = Path(__file__).parent / 'dados'
LOCAL = PASTA / 'contrapeso.json'
CENARIOS = {'exemplo': 'exemplo.json', 'associacao': 'associacao.json'}

CAMPOS_PESSOA = {'id', 'nome', 'disponibilidade', 'competencias', 'esforco_acumulado'}
CAMPOS_TAREFA = {'id', 'nome', 'duracao', 'complexidade', 'responsabilidade',
                 'prioridade', 'competencia'}


def _estrutura_valida(dados):
    """Confere se o JSON tem a forma esperada (evita erros mais à frente)."""
    try:
        for chave, campos in [('pessoas',CAMPOS_PESSOA),('tarefas',CAMPOS_TAREFA)]:
            itens=dados[chave]
            if not isinstance(itens,list): return False
            ids=set()
            for x in itens:
                if not campos <= set(x) or type(x['id']) is not int or x['id']<=0 or x['id'] in ids: return False
                ids.add(x['id'])
                if chave=='pessoas':
                    if not isinstance(x['competencias'],list) or not all(isinstance(c,str) for c in x['competencias']): return False
                    ler_pessoa({**x,'competencias':','.join(x['competencias'])})
                    nums=('disponibilidade','esforco_acumulado')
                else:
                    ler_tarefa(x); nums=('duracao','complexidade','responsabilidade','prioridade')
                if any(type(x[k]) not in (int,float) for k in nums) or not isinstance(x['nome'],str): return False
        return True
    except (TypeError, KeyError, ValueError, AttributeError): return False


def _ler(caminho):
    return json.loads(caminho.read_text(encoding='utf-8'))


def carregar_dados():
    """Carrega os dados guardados; em caso de erro, volta ao cenário de exemplo."""
    if LOCAL.exists():
        try:
            dados=_ler(LOCAL)
            if _estrutura_valida(dados): return dados
        except (OSError,ValueError): pass
        raise RuntimeError('Dados locais inválidos. Preservados; recuperar cópia antes de continuar.')
    return _ler(PASTA / CENARIOS['exemplo'])


def guardar_dados(dados):
    """Grava de forma segura: escreve num ficheiro temporário e só depois substitui."""
    if not _estrutura_valida(dados): raise ValueError('Estrutura inválida.')
    if LOCAL.exists():
        carregar_dados()
        shutil.copy2(LOCAL, LOCAL.with_suffix('.bak'))
    tmp = LOCAL.with_suffix('.tmp')
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(LOCAL)


def repor_cenario(nome):
    """Substitui os dados guardados por um dos cenários de demonstração."""
    if nome not in CENARIOS:
        raise ValueError('Cenário desconhecido.')
    guardar_dados(_ler(PASTA / CENARIOS[nome]))
