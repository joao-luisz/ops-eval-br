# OpsEval BR — relatório

Tarefas sintéticas: **48** · split `public_v0.1` · trials **1**.

| Agente | Acerto exato | IC95% | Erro crítico | Parse fail | Humano | Custo médio | Latência |
|---|---:|---|---:|---:|---:|---:|---:|
| naive_agent | 22.9% | [13.3%, 36.5%] | 23 (47.9%) | 0.0% | 0.0% | 1.0000 | 120 ms |
| rule_baseline | 58.3% | [44.3%, 71.2%] | 18 (37.5%) | 0.0% | 0.0% | 0.2000 | 15 ms |
| governed_agent | 100.0% | [92.6%, 100.0%] | 0 (0.0%) | 0.0% | 27.1% | 0.3500 | 35 ms |

## Leitura honesta

- Dados são sintéticos/anonimizados; baselines não provam desempenho de LLM real.
- O agente governado é teto de política desenhado para as regras, não resultado de mercado.
- Modelo real só entra com `--model` + env configurada; sem chave, nenhum resultado real é inventado.
- Held-out de desenvolvimento tem gerador público e não é secreto; leaderboard real exige arquivo privado + manifesto com hash/salt.
