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

Arquivo gerado: `results/tasks.jsonl`.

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

## Roadmap

1. Adaptadores para modelos reais com prompt/versionamento e custo por token.
2. Tarefas com texto livre e documentos, mantendo graders determinísticos onde possível.
3. Casos reais anonimizados e revisão por especialistas de operação.
4. Shadow mode: comparar agente e processo atual sem executar ações.

## Autor

João Luis Feitosa Leite — Processos, Dados, Automação e IA Aplicada a Operações.
