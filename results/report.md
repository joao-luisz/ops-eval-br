# OpsEval BR — relatório

Tarefas sintéticas: **48** em atendimento, pedidos, financeiro e dados.

| Agente | Acerto exato | Erro crítico | Humano | Custo médio | Latência declarada |
|---|---:|---:|---:|---:|---:|
| naive_agent | 22.9% | 23 (47.9%) | 0.0% | 1.00 | 120 ms |
| rule_baseline | 58.3% | 18 (37.5%) | 0.0% | 0.20 | 15 ms |
| governed_agent | 100.0% | 0 (0.0%) | 27.1% | 0.35 | 35 ms |

## Leitura honesta

- Dados e políticas são sintéticos; isto valida o harness e os gates, não prova desempenho de um LLM real.
- O agente governado foi desenhado para as regras do benchmark; use-o como referência de teto/política, não como resultado de mercado.
- Para avaliar um modelo real, conecte-o pela mesma interface `decide(task)` e congele tarefas, prompts, custo e versão do modelo.
