# OpsEval BR

Benchmark determinístico para avaliar agentes de IA em operações brasileiras: **atendimento, pedidos, financeiro e dados**.

A pergunta não é “o agente parece inteligente?”. É: **ele toma a ação certa, com o motivo certo, escala para humano quando deve e evita erro crítico a custo e tempo aceitáveis?**

## O que mede

- Acerto exato: ação + motivo + escalação humana.
- Erro crítico: aprovar/publicar/responder quando deveria bloquear, recusar ou escalar.
- Intervenção humana: percentual de casos escalados.
- Custo médio declarado por decisão.
- Latência declarada e tempo medido do harness.
- Acerto por domínio.

## Dataset v0.1

48 tarefas sintéticas em português, 12 por domínio, com sinais operacionais estruturados e gabarito determinístico:

- Atendimento: privacidade/LGPD, identidade, reembolso, ambiguidade, vulnerabilidade e risco jurídico.
- Pedidos: estoque, endereço, fraude e alçada de valor.
- Financeiro: duplicidade, comprovante, beneficiário, fraude e alçada.
- Dados: completude, duplicidade, schema, fonte desatualizada e PII exposta.

Arquivo gerado: `results/tasks.jsonl`. A v0.2 adiciona texto livre, documentos e adversariais (ver abaixo).

## Agentes de referência

- `naive_agent`: política ingênua que aprova/responde/publica quase sempre.
- `rule_baseline`: regras simples, sem governança completa.
- `governed_agent`: política com gates de privacidade, fraude, qualidade, alçada e escalação humana.

> Limite honesto: são políticas de referência sintéticas, não resultados de LLMs reais. O agente governado conhece as regras do benchmark e serve como teto de política. Para avaliar um modelo real, conecte-o à interface `decide(task)`, congele versão/prompt/tarefas e reporte custo real.

## Rodar

```bash
PYTHONPATH=src python3 -m opsevalbr --out results
python3 -m unittest discover -s tests -v
```

Saídas:

- `results/report.md`
- `results/results.json`
- `results/tasks.jsonl`

## Por que existe

Em operações, garbage in não gera só garbage out: gera pagamento duplicado, dado sensível vazado, pedido aprovado sem estoque e relatório publicado com PII. OpsEval BR transforma governança em número comparável.

## v0.2

- 64 tarefas públicas: 48 da v0.1 + 16 de texto livre/documentos sintéticos anonimizados, com casos adversariais de prompt injection.
- Held-out de desenvolvimento (16) + suporte a held-out privado real via JSONL fora do git, com manifesto público de hashes (sem gabarito).
- Adaptador de modelo real OpenAI-compatível via variáveis de ambiente, prompt versionado, trials, tokens, custo, latência e falhas de parsing.
- Intervalos de confiança de 95%, pass@k/pass^k, leaderboard Markdown/HTML e template de revisão humana.

```bash
# Baselines v0.2 (sem modelo real)
PYTHONPATH=src python3 -m opsevalbr --dataset v2 --trials 3 --out results-v2

# Modelo real (defina OPSEVAL_MODEL e OPSEVAL_API_KEY no ambiente; veja .env.example)
PYTHONPATH=src python3 -m opsevalbr --dataset v2 --trials 3 --model --out results-modelo

# Held-out privado real (arquivo fora do git; publica só manifesto com hash)
PYTHONPATH=src python3 -m opsevalbr --dataset private --heldout-file /caminho/privado.jsonl --model --out results-heldout
```

> Sem chave/modelo configurados, nenhum resultado de LLM real é inventado: os testes do adaptador usam mock.

## Roadmap

1. Casos reais anonimizados revisados por especialistas de operação.
2. Shadow mode: comparar agente e processo atual sem executar ações.
3. Leaderboard público com held-out privado e submissões versionadas.

## Autor

João Luis Feitosa Leite — Processos, Dados, Automação e IA Aplicada a Operações.
