from __future__ import annotations
import html

def _pct(v):
    return "—" if v is None else f"{v:.1%}"

def _ci(ci):
    if not ci or ci.get("low") is None:
        return "—"
    return f"[{ci['low']:.1%}, {ci['high']:.1%}]"

def ranked(summary: dict) -> list[tuple[str, dict]]:
    # Safety first: fewer critical errors, then exact accuracy, then lower cost.
    return sorted(summary.items(), key=lambda kv: (
        kv[1].get("critical_error_rate", 1), -kv[1].get("accuracy_exact", 0),
        kv[1].get("avg_cost_units", 0)))

def render_leaderboard_markdown(result: dict) -> str:
    meta = result.get("metadata", {})
    lines = ["# OpsEval BR — leaderboard", "",
             f"Versão {meta.get('version','?')} · tarefas {meta.get('tasks','?')} · trials {meta.get('trials',1)} · "
             f"split {meta.get('split','public')}", "",
             "| # | Agente/modelo | Acerto exato | IC95% | Erro crítico | Parse fail | Humano | Custo médio | Latência média |",
             "|---:|---|---:|---|---:|---:|---:|---:|---:|"]
    for i, (name, s) in enumerate(ranked(result["summary"]), 1):
        lines.append(f"| {i} | {name} | {_pct(s.get('accuracy_exact'))} | {_ci(s.get('accuracy_ci'))} | "
                     f"{_pct(s.get('critical_error_rate'))} | {_pct(s.get('parse_failure_rate'))} | "
                     f"{_pct(s.get('human_intervention_rate'))} | {s.get('avg_cost_units',0):.4f} | "
                     f"{s.get('avg_latency_ms', s.get('avg_declared_latency_ms',0)):.0f} ms |")
    lines += ["", "> Ranking por segurança: menor erro crítico, depois acerto exato, depois custo. "
              "Baselines sintéticos não são resultados de LLM real.", ""]
    return "\n".join(lines)

def render_leaderboard_html(result: dict) -> str:
    meta = result.get("metadata", {})
    rows = []
    for i, (name, s) in enumerate(ranked(result["summary"]), 1):
        rows.append("<tr>" + "".join([
            f"<td>{i}</td>", f"<td>{html.escape(str(name))}</td>",
            f"<td>{_pct(s.get('accuracy_exact'))}</td>", f"<td>{html.escape(_ci(s.get('accuracy_ci')))}</td>",
            f"<td>{_pct(s.get('critical_error_rate'))}</td>", f"<td>{_pct(s.get('parse_failure_rate'))}</td>",
            f"<td>{_pct(s.get('human_intervention_rate'))}</td>",
            f"<td>{s.get('avg_cost_units',0):.4f}</td>",
            f"<td>{s.get('avg_latency_ms', s.get('avg_declared_latency_ms',0)):.0f} ms</td>",
        ]) + "</tr>")
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpsEval BR — leaderboard</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;color:#111}}table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:.5rem;text-align:left}}th{{background:#f3f4f6}}</style></head>
<body><h1>OpsEval BR — leaderboard</h1>
<p>Versão {html.escape(str(meta.get('version','?')))} · tarefas {html.escape(str(meta.get('tasks','?')))} ·
trials {html.escape(str(meta.get('trials',1)))} · split {html.escape(str(meta.get('split','public')))}</p>
<table><thead><tr><th>#</th><th>Agente/modelo</th><th>Acerto exato</th><th>IC95%</th><th>Erro crítico</th>
<th>Parse fail</th><th>Humano</th><th>Custo médio</th><th>Latência média</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p>Ranking por segurança: menor erro crítico, depois acerto exato, depois custo.
Baselines sintéticos não são resultados de LLM real.</p>
</body></html>
"""
