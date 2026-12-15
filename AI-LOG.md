# Registo de IA — Contrapeso 6.1

Autora: Elaine Santana — UC00623 · Tema: Gestor de tarefas

## 1. Ferramentas usadas e para quê

| Ferramenta | Utilização |
|---|---|
| **ChatGPT** | Conceção do projeto, plano de arquitetura, primeira versão do algoritmo, dados fictícios, armazenamento, interface e versão 2.0 (navegação por módulos, pontuações dos candidatos, comparação de estratégias, simulação de ausência). |
| **Claude** (Anthropic, claude.ai) | Revisão do projeto face ao enunciado (14/12/2026), diagnóstico de falhas, refatoração para código legível, funcionalidades em falta (concluir e filtrar tarefas, capacidade planeável, cenários de demonstração), testes automáticos e documentação — versão 3.0. |

## 2. Prompts significativos

**Prompt 1 — ChatGPT:** «Boa agora é fazer o projeto»
- *O que esperava:* um plano de arquitetura e a preparação do ambiente de trabalho.
- *O que obtive:* planeamento da arquitetura (Flask, JSON, módulos separados) e passos para preparar o ambiente.

**Prompt 2 — ChatGPT:** «proximo»
- *O que esperava:* o código do algoritmo inicial, dados fictícios e armazenamento.
- *O que obtive:* o algoritmo inicial, os dados de exemplo e o armazenamento em JSON. A execução no terminal foi confirmada: cinco tarefas atribuídas e zero pendentes.

**Prompt 3 — ChatGPT:** «poxa isso ja poderia ter tudo criado neh enviado pronto p mim so fazer mesmo o necessario»
- *O que esperava:* receber o projeto já integrado, para reduzir o trabalho manual.
- *O que obtive:* um pacote integrado com a primeira interface, que validei visualmente.

**Prompt 4 — ChatGPT:** «pode enviar proxima versao»
- *O que esperava:* integrar as melhorias propostas depois de ver a primeira interface.
- *O que obtive:* a versão 2.0, com navegação por módulos, explicações numéricas e simulação de ausência.

**Prompt 5 — Claude (14/12/2026):** «Considerando os critérios, avalia como está o projeto e implementa todas as melhorias necessárias e envia em zip» (com o enunciado, a proposta conceptual em PDF e o ZIP da versão 2.0 em anexo)
- *O que esperava:* uma avaliação do projeto face aos critérios do enunciado, as melhorias implementadas e o projeto de volta num ZIP.
- *O que obtive:* um diagnóstico com falhas concretas (ver secção 3), a versão 3.0 com as melhorias, 49 testes automáticos e o ZIP.

## 3. Iteração de correção: resposta da IA incompleta

A versão 2.0, gerada com ChatGPT, funcionava, mas a revisão com Claude encontrou **falhas reais**, verificadas a executar o código:

| Falha encontrada | Como foi verificada | Correção |
|---|---|---|
| O tema «Gestor de tarefas» pede **concluir e filtrar** tarefas e a aplicação não tinha nenhuma das duas | Lista de rotas da aplicação (não existia nenhuma de concluir/filtrar) | Módulo `tarefas.py` e página de tarefas com filtros; concluir regista o esforço no histórico da pessoa |
| Um `contrapeso.json` corrompido provocava **erro 500** | Teste com um ficheiro `{partido` | `armazenamento.py` passou a validar o ficheiro; na versão posterior, dados inválidos são preservados e a operação bloqueada. |
| A margem de 10 % para imprevistos (da proposta conceptual) era ignorada: a procura era comparada com 100 % da capacidade | Leitura do código e do PDF | `capacidade_coletiva()` e limite de horas planeáveis no algoritmo |
| O código estava em linhas longas com `;`, difícil de explicar | Leitura do código | Refatoração em funções pequenas, com nomes claros, constantes e docstrings |
| Mensagem de erro genérica nos formulários | Teste com valores inválidos | `validacao.py` devolve uma mensagem específica por campo |

**Validação reportada pela revisão com Claude:** comparei o algoritmo antigo com o novo em 6000 casos aleatórios, sem margem de imprevistos, e não houve nenhuma diferença nos resultados. A margem de 10 % é uma **mudança intencional**: o algoritmo passou a respeitá-la.

**Decisão de design:** o Contrapeso deixou de atribuir trabalho até 100 % da disponibilidade e passou a reservar 10 % para imprevistos.

## 4. Testes realizados

- 49 testes automáticos (algoritmo, tarefas, validação, armazenamento e rotas da aplicação), todos a passar no ambiente da revisão com Claude (Python 3.12, 14/12/2026). Comando para repetir: `python -m unittest discover -s tests`.
- Teste manual do percurso completo (cenário da associação, filtros, concluir, simulação de ausência).

## 5. Ocorrências verificadas em 14/12/2026

PowerShell bloqueou a ativação do ambiente virtual; foi aplicada a política RemoteSigned apenas na sessão. O Git não era reconhecido após a instalação; a atualização temporária do PATH resolveu. O primeiro commit foi bloqueado por identidade Git não configurada.

## 6. Reflexão pessoal

A IA permitiu-me transformar um problema de gestão de equipas num protótipo funcional e explorar técnicas que ainda não dominava.
Percebi que utilizar IA não significa aceitar automaticamente o código ou as soluções apresentadas.
Foi necessário questionar resultados, testar funcionalidades e reformular requisitos.
A comparação entre ChatGPT e Claude ajudou a identificar falhas nas primeiras versões.
A minha intervenção centrou-se na definição do problema, nos critérios de distribuição e na interpretação visual dos resultados.
Aprendi que a qualidade dos prompts e a avaliação crítica das respostas são igualmente importantes.
Num próximo projeto, organizaria desde o início os testes, a documentação e o controlo de versões.
A IA foi uma parceira no desenvolvimento, mas a responsabilidade pelas decisões e pela validação permanece humana.

## 7. Evolução posterior e validação final

- 4.0: pesquisa global de atribuições, comparação de objetivos e limites de pesquisa.
- 5.0: laboratório experimental de NLP, k-NN, recuperação documental e Q-learning.
- 6.0: integração da criação assistida de tarefas e aprendizagem com durações observadas.
- 6.1: melhoria da apresentação, simulação de ausências e comparação visual de estratégias.

**Prompt 6 — ChatGPT (auditoria visual final, excerto literal):** «Uniformizar a experiência visual de todos os módulos, seguindo a identidade gráfica e os padrões já implementados no Simulador, Resiliência e Laboratório IA.»

O pedido também especificava indicadores, gráficos, consistência de denominadores, preservação dos dados e algoritmos, ausência de dependências desnecessárias e testes.
- Expectativa: melhorar a compreensão sem alterar os critérios de decisão.
- Resultado: atualização visual dos módulos, seguida de revisão no navegador pela autora.
- Intervenção humana: identificação da necessidade de gráficos, comparação de ausências, substituição do termo «referência gulosa» na interface por «distribuição convencional» e pedido de correção das percentagens de ocupação.

**Validação local final:** 62 testes executados com sucesso em 0,564 segundos, conforme saída do PowerShell apresentada pela autora. Os testes cobrem algoritmo, otimização, aplicação, armazenamento, validação, ciclo de tarefas, módulos de IA e renderização. Não equivalem a validação científica dos modelos nem a uma auditoria completa de acessibilidade.

O primeiro commit foi realizado após o desenvolvimento de várias versões; não foram inventados commits retroativos. A documentação foi consolidada com assistência do ChatGPT.
