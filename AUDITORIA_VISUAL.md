# Contrapeso 6.1 — Auditoria visual final

## Âmbito

Uniformização da apresentação sem alteração intencional dos algoritmos, pesos ou modelos de IA. A atualização visual incluiu componentes de apresentação e cálculos de indicadores. Esta revisão documental não altera código nem dados.

| Módulo | Melhorias |
|---|---|
| Visão geral | Grelha de indicadores, capacidade e ocupação planeável. |
| Pessoas | Cartões, competências e matriz de cobertura. |
| Tarefas | Indicadores, progresso e etiquetas de estados e categorias. |
| Distribuição | Resumo, ocupação e indicadores comparativos, aprovação após resultados. |
| Histórico | Cartões dos planos e horas previstas; evolução apenas com dados comparáveis. |
| Simulador | Impacto da reserva, comparação de estratégias, cobertura e indicadores individuais. |
| Resiliência | Capacidade antes/depois, ocupação, alterações e dependências. |
| Laboratório IA | Apresentação dos resultados experimentais e explicações. |

## Critérios de interpretação

Ocupação planeável = horas atribuídas / capacidade planeável. Prioridade alta: 4–5 para apresentação. Competência com uma pessoa habilitada não equivale necessariamente a dependência crítica de tarefa. Histórico usa horas previstas guardadas, sem inferir execução. Amplitude menor indica maior equilíbrio na métrica definida, não justiça absoluta.

## Ficheiros da atualização visual final

`app.py`, `static/estilo.css`, `templates/visual_macros.html`, `templates/paginas/visao.html`, `pessoas.html`, `tarefas.html`, `distribuicao.html`, `historico.html` (na mesma pasta de páginas), `tests/test_visual.py` e este documento. As melhorias anteriores do simulador e resiliência foram distribuídas separadamente.

## Validação

A autora executou localmente a suite completa: 62 testes em 0,564 segundos, resultado OK. A revisão visual no navegador foi aceite pela autora. O teste de renderização inclui cenários normal e vazio e histórico com duas semanas, conforme relatório da atualização.

Não foi realizada nesta revisão documental uma nova execução dos testes nem uma auditoria independente de acessibilidade, responsividade em todos os dispositivos ou instalação limpa. A validação a 100% de zoom e a confirmação de proteção das ações de reposição devem ser verificadas caso ainda não tenham sido testadas.
