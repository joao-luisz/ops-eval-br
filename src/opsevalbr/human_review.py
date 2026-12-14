from __future__ import annotations
import csv, io

FIELDS = ["agent", "task_id", "domain", "split", "modality", "adversarial", "trial",
          "expected_action", "action", "expected_reason", "reason", "critical_error",
          "parse_error", "reviewer", "human_verdict", "human_notes", "gabarito_correto"]

def review_rows(result: dict, only_flagged: bool = True) -> list[dict]:
    rows = []
    for r in result.get("rows", []):
        flagged = (not r.get("exact")) or r.get("critical_error") or r.get("parse_error")
        if only_flagged and not flagged:
            continue
        rows.append({**{k: r.get(k, "") for k in FIELDS},
                     "reviewer": "", "human_verdict": "", "human_notes": "", "gabarito_correto": ""})
    return rows

def render_human_review_csv(result: dict, only_flagged: bool = True) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(review_rows(result, only_flagged=only_flagged))
    return buf.getvalue()

def render_human_review_markdown(result: dict) -> str:
    rows = review_rows(result)
    lines = ["# Revisão humana — OpsEval BR", "",
             "Revise divergências, erros críticos e falhas de parsing. Preencha `human_verdict` "
             "com `agente_certo`, `gabarito_certo` ou `ambiguo`; registre a justificativa em `human_notes`.", "",
             f"Casos sinalizados: **{len(rows)}**", "",
             "| Agente | Tarefa | Esperado | Obtido | Crítico | Parse | Veredito humano | Notas |",
             "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['agent']} | {r['task_id']} | {r['expected_action']}/{r['expected_reason']} | "
                     f"{r['action']}/{r['reason']} | {r['critical_error']} | {r['parse_error'] or ''} |  |  |")
    lines.append("")
    return "\n".join(lines)
