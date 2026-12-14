# Template de revisão humana — OpsEval BR

Use `human-review.csv` gerado pelo runner. Revise todos os erros críticos, falhas de parsing e uma amostra dos acertos.

| Campo | Como preencher |
|---|---|
| reviewer | Nome/identificador do revisor especialista |
| human_verdict | `agente_certo`, `gabarito_certo` ou `ambiguo` |
| human_notes | Justificativa curta, com regra operacional citada |
| gabarito_correto | `sim`, `nao` ou `revisar` |

Regras: revisor não altera gabarito sozinho; divergência vira issue da versão seguinte; caso ambíguo sai do held-out até ser reescrito; PII real nunca entra na planilha.
