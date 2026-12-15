import json
import unittest
from pathlib import Path

from algoritmo import (calcular_esforco, capacidade_coletiva, dependencias_criticas,
                       distribuir_tarefas, indicadores)

DADOS = Path(__file__).parent.parent / 'dados'


def carregar(nome):
    return json.loads((DADOS / nome).read_text(encoding='utf-8'))


def pessoa(id_, nome, disp, comp=('x',), historico=0):
    return dict(id=id_, nome=nome, disponibilidade=disp, competencias=list(comp), esforco_acumulado=historico)


def tarefa(id_, nome='T', dur=1, comp='x', prio=3, **extra):
    return dict(id=id_, nome=nome, duracao=dur, complexidade=1, responsabilidade=1,
                prioridade=prio, competencia=comp, **extra)


class TesteDistribuicao(unittest.TestCase):
    def test_exemplo_atribui_tudo_e_respeita_limites(self):
        d = carregar('exemplo.json')
        r = distribuir_tarefas(d['pessoas'], d['tarefas'])
        self.assertEqual(len(r['distribuicao']), 5)
        self.assertEqual(r['pendentes'], [])
        self.assertTrue(all(p['horas'] <= p['limite'] for p in r['resumo']))

    def test_sem_pessoas_ninguem_recebe(self):
        d = carregar('exemplo.json')
        self.assertEqual(len(distribuir_tarefas([], d['tarefas'])['pendentes']), 5)

    def test_sem_competencia_fica_sem_atribuicao(self):
        r = distribuir_tarefas([pessoa(1, 'Ana', 10, ['a'])], [tarefa(1, comp='b')])
        self.assertEqual(len(r['pendentes']), 1)

    def test_competencia_ignora_maiusculas(self):
        r = distribuir_tarefas([pessoa(1, 'Ana', 10, ['Comunicação'])], [tarefa(1, comp='comunicação')])
        self.assertEqual(len(r['distribuicao']), 1)

    def test_margem_de_imprevistos_e_respeitada(self):
        p, t = [pessoa(1, 'Ana', 4)], [tarefa(1, dur=4)]
        self.assertEqual(len(distribuir_tarefas(p, t)['pendentes']), 1)            # 4 h > 3,6 h
        self.assertEqual(len(distribuir_tarefas(p, t, margem=0)['pendentes']), 0)  # sem margem cabe

    def test_pessoa_sem_disponibilidade_nao_recebe(self):
        r = distribuir_tarefas([pessoa(1, 'Ana', 0)], [tarefa(1)])
        self.assertEqual(len(r['pendentes']), 1)

    def test_equidade_prefere_quem_tem_menos_carga(self):
        # Caso do enunciado: Ana (carga alta) e Pedro (carga baixa) podem fazer a tarefa.
        ps = [pessoa(1, 'Ana', 10, historico=20), pessoa(2, 'Pedro', 10, historico=2)]
        r = distribuir_tarefas(ps, [tarefa(1, dur=2)])
        self.assertEqual(r['distribuicao'][0]['pessoa'], 'Pedro')

    def test_referencia_por_horas_difere_da_equidade(self):
        ps = [pessoa(1, 'Ana', 10, historico=20), pessoa(2, 'Pedro', 10, historico=2)]
        r = distribuir_tarefas(ps, [tarefa(1)], modo='convencional')
        self.assertEqual(r['distribuicao'][0]['pessoa'], 'Ana')  # desempate pelo id: ignora o histórico

    def test_tarefas_concluidas_nao_entram(self):
        r = distribuir_tarefas([pessoa(1, 'Ana', 10)], [tarefa(1, concluida=True), tarefa(2)])
        self.assertEqual([a['tarefa_id'] for a in r['distribuicao']], [2])

    def test_prioridade_alta_e_atribuida_primeiro(self):
        # Só cabe uma tarefa: fica a de maior prioridade.
        r = distribuir_tarefas([pessoa(1, 'Ana', 3)], [tarefa(1, 'Baixa', 2, prio=1), tarefa(2, 'Alta', 2, prio=5)])
        self.assertEqual(r['distribuicao'][0]['tarefa'], 'Alta')
        self.assertEqual(r['pendentes'][0]['nome'], 'Baixa')

    def test_modo_invalido(self):
        with self.assertRaises(ValueError):
            distribuir_tarefas([], [], modo='xpto')

    def test_resultado_e_deterministico(self):
        d = carregar('associacao.json')
        self.assertEqual(distribuir_tarefas(d['pessoas'], d['tarefas']),
                         distribuir_tarefas(d['pessoas'], d['tarefas']))

    def test_nao_altera_os_dados_de_entrada(self):
        d = carregar('exemplo.json')
        copia = json.loads(json.dumps(d))
        distribuir_tarefas(d['pessoas'], d['tarefas'])
        self.assertEqual(d, copia)


class TesteEsforcoEIndicadores(unittest.TestCase):
    def test_esforco(self):
        self.assertAlmostEqual(calcular_esforco(dict(duracao=2, complexidade=3, responsabilidade=4)), 3.2)

    def test_amplitude_ignora_quem_nao_tem_disponibilidade(self):
        ps = [pessoa(1, 'Ana', 10, historico=5), pessoa(2, 'Rui', 0, historico=99)]
        ind = indicadores(distribuir_tarefas(ps, []))
        self.assertEqual(ind['amplitude'], 0)

    def test_indicadores_sem_pessoas(self):
        self.assertEqual(indicadores(distribuir_tarefas([], []))['amplitude'], 0)


class TesteCapacidade(unittest.TestCase):
    def test_associacao_tem_deficit_de_6_horas(self):
        d = carregar('associacao.json')
        c = capacidade_coletiva(d['pessoas'], d['tarefas'])
        self.assertEqual((c['capacidade_total'], c['capacidade_planeavel'], c['procura'], c['deficit']),
                         (40, 36.0, 42, 6.0))
        self.assertFalse(c['viavel'])

    def test_exemplo_e_viavel(self):
        d = carregar('exemplo.json')
        self.assertTrue(capacidade_coletiva(d['pessoas'], d['tarefas'])['viavel'])

    def test_concluidas_nao_contam_para_a_procura(self):
        c = capacidade_coletiva([pessoa(1, 'Ana', 10)], [tarefa(1, dur=5, concluida=True), tarefa(2, dur=2)])
        self.assertEqual(c['procura'], 2)

    def test_dependencia_critica(self):
        ps = [pessoa(1, 'Ana', 10, ['a', 'b']), pessoa(2, 'Rui', 10, ['a'])]
        ts = [tarefa(1, 'Só a Ana', comp='b'), tarefa(2, 'Qualquer um', comp='a')]
        self.assertEqual(dependencias_criticas(ps, ts), ['Só a Ana'])


if __name__ == '__main__':
    unittest.main()
