# Contrapeso 6.1

**Distribuir com justiça. Crescer em conjunto.**

Elaine Santana · UC00623 — Programar com sistemas de Inteligência Artificial · Tema: Gestor de tarefas

## Problema e objetivo

Protótipo local de apoio à decisão para equipas e associações portuguesas. Procura distribuir tarefas considerando competências, disponibilidade, esforço acumulado, trabalho invisível e oportunidades de desenvolvimento. A decisão final pertence à pessoa responsável pela equipa. Desenvolvido com assistência de ChatGPT e Claude (ver AI-LOG.md).

## Módulos

| Módulo | Funcionalidade |
|---|---|
| Visão geral | Indicadores, capacidade, reserva e ocupação individual. |
| Pessoas | Gestão de pessoas, competências e matriz de cobertura. |
| Tarefas | Criação manual ou assistida, filtros, edição, conclusão e reabertura. |
| Distribuição | Proposta explicável, indicadores individuais, aprovação e exportação CSV da proposta padrão. |
| Simulador | Comparação de distribuição convencional, eficiência, equidade e sustentabilidade. |
| Resiliência | Simulação de ausência sem modificar o plano guardado. |
| Histórico | Fotografias dos planos aprovados e horas previstas. |
| Laboratório IA | NLP, previsão de duração, Q-learning e consulta documental. |

## Instalação e execução no Windows

Python 3.14.2 utilizado pela autora. Na pasta do projeto, executar no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Abrir http://127.0.0.1:5050. Se o ambiente virtual já existir, basta o último comando para arrancar. Não necessita de MySQL nem de API externa. Os cenários incluídos são fictícios. A reposição de cenário substitui dados locais; guardar cópia primeiro.

## Motor de decisão

`algoritmo.py` conserva a referência gulosa. `otimizador.py` percorre atribuições possíveis, incluindo deixar uma tarefa pendente. Respeita competência e horas planeáveis. Ordena por prioridade e escassez de candidatos. Maximiza primeiro a soma das prioridades e depois o número de tarefas. Eficiência maximiza horas; equidade minimiza amplitude de esforço relativo, depois dispersão de trabalho invisível e oportunidades; sustentabilidade minimiza combinação experimental dessas dispersões. A amplitude é máximo menos mínimo das cargas divididas pela disponibilidade. A poda elimina ramos cuja prioridade máxima possível é inferior à melhor conhecida. Retrocesso desfaz a escolha antes de experimentar outra. Até 40 mil estados e 60 tarefas; se ultrapassar limites não prova ótimo. Acima de 60 tarefas recorre à referência gulosa ponderada. A pesquisa é exponencial no pior caso. Os pesos não são validados cientificamente. O esforço é duração × (1 + 0,15 × (complexidade − 1) + 0,10 × (responsabilidade − 1)).

A interface denomina a referência gulosa «Distribuição convencional». A ocupação visual planeável usa horas atribuídas divididas pela capacidade planeável; a amplitude de esforço é uma métrica distinta. A reserva padrão é 10%.

## Inteligência artificial integrada

- **NLP:** Naive Bayes multinomial com corpus manual para sugerir competência; prioridade e invisibilidade seguem regras. A proposta exige revisão humana.
- **ML:** regressão k-NN para estimar duração, com 80 exemplos sintéticos de treino e 20 de teste. Usa também durações observadas até existirem cinco exemplos reais, passando então a utilizar apenas os reais. Reabrir uma tarefa remove o respetivo exemplo. A MAE apresentada é sintética, não valida desempenho real.
- **RL:** Q-learning tabular, comparação com otimização e método convencional no mesmo subconjunto (até cinco pessoas e oito tarefas), margem de 10%. Treino e avaliação no mesmo cenário; não garante ótimo nem generalização.
- **Consulta documental/RAG:** recuperação lexical de documentos fictícios, podendo incluir indicadores agregados sem nomes. Geração opcional com Ollama local (`ministral-3:3b`, contexto 2048, máximo 256 tokens, timeout 180 s). Sem Ollama, funciona apenas a recuperação documental. Para ativar a geração, instalar Ollama separadamente, executar `ollama pull ministral-3:3b` e manter o serviço ativo. Configuração opcional pela variável `CONTRAPESO_MODELO`. Verificar as fontes e respostas; não incluir modelos no ZIP.

## Arquitetura

Python, Flask, HTML, CSS, JavaScript e JSON. `app.py`: rotas; `algoritmo.py`: referência e indicadores; `otimizador.py`: pesquisa global; `tarefas.py`: ciclo de vida; `validacao.py`: formulários; `armazenamento.py`: persistência e backup; `inteligencia.py`: técnicas de IA; `templates/` e `static/`: interface; `tests/`: testes; `documentos/`: corpus demonstrativo; `dados/`: cenários e persistência local.

## Testes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Resultado local reportado pela autora na versão 6.1: **62 testes aprovados em 0,564 segundos**. O contraexemplo de duas tarefas demonstra uma limitação da escolha sequencial. Os testes não constituem validação científica ou garantia de ausência de erros.

## Evolução

1.0–2.0: protótipo, módulos e simulação; 3.0: refatoração, filtros, conclusão e reserva; 4.0: otimização global; 5.0: laboratório IA; 6.0: ciclo integrado; 6.1: melhorias visuais e explicabilidade. Ver AI-LOG.md e AUDITORIA_VISUAL.md.

## Limitações e utilização responsável

Protótipo local de utilizador único: não publicar o servidor na Internet; sem autenticação, CSRF ou concorrência transacional. Planos são fotografias históricas, não bloqueiam futuras propostas. Histórico de esforço realizado continua acumulado, sem janela móvel. Formação cruzada é recomendação, não execução de plano formativo. Oportunidades são tarefas já elegíveis. Não diagnostica burnout, não garante justiça absoluta, nem prova inovação científica. JSON inválido bloqueia a operação em vez de substituir silenciosamente dados. Cópia .bak conserva a versão anterior; restaurar manualmente com servidor parado. Dados locais excluídos do Git.

Os modelos são experimentais. Não utilizar dados confidenciais nos cenários de demonstração. O histórico apresenta dados guardados à data da aprovação, não uma reconstrução com dados atuais.

## Entrega

Repositório público com código, README, AI-LOG e .gitignore. Convidar o docente `rsilva1977` e confirmar acesso. ZIP Moodle inferior a 20 MB, com código e LINK_REPOSITORIO.txt preenchido; excluir `.git`, `.venv`, caches, dados locais, backups e modelos. Manter os cenários fictícios necessários à execução.
