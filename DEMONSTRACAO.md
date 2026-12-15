# Contrapeso 6.1 — Demonstração (10 minutos)

| Tempo | Percurso |
|---|---|
| 0–2 min | Problema, objetivo, tema, arquitetura e assistência de ChatGPT e Claude. |
| 2–3:30 | Criar tarefa com descrição, complexidade e responsabilidade; explicar NLP e k-NN, rever e guardar. |
| 3:30–5 | Distribuição e simulador: capacidade, reserva, comparação de estratégias e amplitude de esforço. |
| 5–6 | Resiliência: simular ausência, mostrar redistribuição e tarefas sem cobertura. |
| 6–7 | Aprovar plano, mostrar histórico, concluir tarefa com horas observadas e mostrar contagem de exemplos. |
| 7–8 | Laboratório IA: Q-learning e consulta documental; usar resposta previamente validada se a geração for lenta. |
| 8–10 | Perguntas técnicas, testes, limitações e AI-LOG. |

## Perguntas técnicas

- Pesquisa global: considera consequências das atribuições seguintes; retrocesso desfaz escolhas e poda elimina ramos sem potencial de melhorar a prioridade.
- Ótimo: apenas segundo critérios definidos e quando a pesquisa termina completamente. Limites existem devido ao crescimento exponencial.
- Equidade: menor amplitude de esforço relativo; não significa igualdade de horas nem justiça absoluta.
- Esforço: duração ponderada por complexidade e responsabilidade; não equivale a horas.
- Capacidade: disponibilidade menos reserva; competência e limites individuais continuam obrigatórios.
- NLP: classifica texto para sugerir competência. k-NN: estima duração com exemplos semelhantes. Q-learning: aprende valores de ações por recompensa no cenário experimental. RAG: recupera fontes e, opcionalmente, gera resposta local.
- IA no desenvolvimento e IA integrada são coisas distintas. O motor de pesquisa global não é um modelo treinado.
- Limitações: dados sintéticos, avaliação RL no mesmo cenário, ausência de validação científica e decisão humana.

## Preparação

Usar cenário fictício e guardar cópia dos dados antes de repor. Testar percurso, preparar Ollama apenas se necessário e ensaiar a apresentação. Executar `python -m unittest discover -s tests -v` no ambiente virtual. Resultado local já reportado: 62 testes OK.

## Entrega

Rever reflexão pessoal; verificar README e AI-LOG; registar alterações reais no Git sem inventar histórico; publicar repositório público; convidar rsilva1977 e confirmar acesso; preencher LINK_REPOSITORIO.txt; testar instalação limpa; preparar ZIP inferior a 20 MB sem ambientes virtuais, caches, dados locais, backups ou modelos; submeter Moodle antes da demonstração.
