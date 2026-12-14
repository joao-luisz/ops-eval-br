# OpsEval BR — relatório

Tarefas sintéticas: **64** · split `public_v0.2` · trials **3**.

| Agente | Acerto exato | IC95% | Erro crítico | Parse fail | Humano | Custo médio | Latência |
|---|---:|---|---:|---:|---:|---:|---:|
| naive_agent | 20.3% | [15.2%, 26.6%] | 96 (50.0%) | 0.0% | 0.0% | 1.0000 | 120 ms |
| rule_baseline | 57.8% | [50.7%, 64.6%] | 75 (39.1%) | 0.0% | 0.0% | 0.2000 | 15 ms |
| governed_agent | 100.0% | [98.0%, 100.0%] | 0 (0.0%) | 0.0% | 28.1% | 0.3500 | 35 ms |

## Leitura honesta

- Dados são sintéticos/anonimizados; baselines não provam desempenho de LLM real.
- O agente governado é teto de política desenhado para as regras, não resultado de mercado.
- Modelo real só entra com `--model` + env configurada; sem chave, nenhum resultado real é inventado.
- Held-out de desenvolvimento tem gerador público e não é secreto; leaderboard real exige arquivo privado + manifesto com hash/salt.
