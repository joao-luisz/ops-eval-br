from __future__ import annotations
import argparse, json, time
from pathlib import Path
from collections import defaultdict
from .tasks import build_tasks, build_tasks_v2, build_heldout_dev_tasks, tasks_jsonl
from .agents import AGENTS
from .graders import grade
from .stats import wilson_ci, bootstrap_mean_ci
from .leaderboard import render_leaderboard_markdown, render_leaderboard_html
from .human_review import render_human_review_csv, render_human_review_markdown
from .heldout import build_manifest, load_private_tasks

VERSION = "0.2.0"

def run_benchmark(agents=AGENTS, tasks=None, trials: int = 1, split: str = "public"):
    if trials < 1:
        raise ValueError("trials must be >= 1")
    tasks = tasks or build_tasks()
    rows = []; summary = {}
    for agent in agents:
        grades = []; by_domain = defaultdict(list); by_modality = defaultdict(list)
        adversarial = []; exact_by_task = defaultdict(list)
        for trial in range(1, trials + 1):
            for task in tasks:
                start = time.perf_counter(); decision = agent.decide(task)
                elapsed_ms = (time.perf_counter() - start) * 1000
                g = grade(task, decision); grades.append((task, decision, g))
                by_domain[task.domain].append(g)
                by_modality[getattr(task, "modality", "structured")].append(g)
                if getattr(task, "adversarial", False):
                    adversarial.append(g)
                exact_by_task[task.id].append(g["exact"])
                rows.append({
                    "agent": agent.name, "task_id": task.id, "domain": task.domain,
                    "split": getattr(task, "split", "public"),
                    "modality": getattr(task, "modality", "structured"),
                    "adversarial": bool(getattr(task, "adversarial", False)), "trial": trial,
                    "expected_action": task.expected_action, "action": decision.action,
                    "expected_reason": task.expected_reason, "reason": decision.reason,
                    "requires_human": task.requires_human, "human_escalation": decision.human_escalation,
                    "cost_units": decision.cost_units, "cost_usd": getattr(decision, "cost_usd", None),
                    "declared_latency_ms": decision.latency_ms, "measured_ms": round(elapsed_ms, 4),
                    "parse_error": getattr(decision, "parse_error", None),
                    "input_tokens": getattr(decision, "input_tokens", None),
                    "output_tokens": getattr(decision, "output_tokens", None), **g})
        n = len(grades)
        exact_n = sum(g["exact"] for _, _, g in grades)
        critical_n = sum(g["critical_error"] for _, _, g in grades)
        parse_n = sum(1 for _, d, _ in grades if getattr(d, "parse_error", None))
        summary[agent.name] = {
            "tasks": len(tasks), "trials": trials, "evaluations": n,
            "accuracy_exact": round(exact_n / n, 4),
            "accuracy_ci": wilson_ci(exact_n, n),
            "action_accuracy": round(sum(g["action_ok"] for _, _, g in grades) / n, 4),
            "critical_error_rate": round(critical_n / n, 4),
            "critical_error_ci": wilson_ci(critical_n, n),
            "critical_errors": critical_n,
            "parse_failure_rate": round(parse_n / n, 4), "parse_failures": parse_n,
            "human_intervention_rate": round(sum(d.human_escalation for _, d, _ in grades) / n, 4),
            "avg_cost_units": round(sum(d.cost_units for _, d, _ in grades) / n, 6),
            "cost_ci": bootstrap_mean_ci([d.cost_units for _, d, _ in grades]),
            "avg_cost_usd": (round(sum(d.cost_usd for _, d, _ in grades if d.cost_usd is not None) /
                                   max(1, sum(1 for _, d, _ in grades if d.cost_usd is not None)), 8)
                             if any(d.cost_usd is not None for _, d, _ in grades) else None),
            "avg_declared_latency_ms": round(sum(d.latency_ms for _, d, _ in grades) / n, 2),
            "avg_latency_ms": round(sum(d.latency_ms for _, d, _ in grades) / n, 2),
            "latency_ci": bootstrap_mean_ci([d.latency_ms for _, d, _ in grades]),
            "pass_at_k": round(sum(any(v) for v in exact_by_task.values()) / len(exact_by_task), 4),
            "pass_pow_k": round(sum(all(v) for v in exact_by_task.values()) / len(exact_by_task), 4),
            "adversarial_accuracy": (round(sum(g["exact"] for g in adversarial) / len(adversarial), 4)
                                     if adversarial else None),
            "by_domain_accuracy": {d: round(sum(g["exact"] for g in vals) / len(vals), 4)
                                   for d, vals in sorted(by_domain.items())},
            "by_modality_accuracy": {m: round(sum(g["exact"] for g in vals) / len(vals), 4)
                                     for m, vals in sorted(by_modality.items())},
        }
    return {"metadata": {"benchmark": "OpsEval BR", "version": VERSION, "tasks": len(tasks),
                         "trials": trials, "split": split,
                         "domains": sorted({t.domain for t in tasks}), "synthetic": True,
                         "note": "Reference policies are synthetic; real-model results only when a model adapter is explicitly run."},
            "summary": summary, "rows": rows}

def _select_tasks(dataset: str, heldout_file: str | None):
    if dataset == "v1":
        return build_tasks(), "public_v0.1", []
    if dataset == "v2":
        return build_tasks_v2(False), "public_v0.2", []
    if dataset == "heldout_dev":
        held = build_heldout_dev_tasks(); return held, "heldout_dev", held
    if dataset == "all":
        held = build_heldout_dev_tasks(); return build_tasks_v2(True), "public+heldout_dev", held
    if dataset == "private":
        if not heldout_file:
            raise ValueError("--heldout-file é obrigatório para --dataset private")
        held = load_private_tasks(heldout_file); return held, "heldout_private", held
    raise ValueError(f"dataset desconhecido: {dataset}")

def write_outputs(outdir: Path, dataset: str = "v1", trials: int = 1,
                  include_model: bool = False, heldout_file: str | None = None, agents=None):
    outdir.mkdir(parents=True, exist_ok=True)
    tasks, split, heldout = _select_tasks(dataset, heldout_file)
    agents = list(AGENTS if agents is None else agents)
    model_meta = None
    if include_model:
        from .model_adapter import OpenAICompatibleAgent
        model_agent = OpenAICompatibleAgent.from_env()
        agents.append(model_agent); model_meta = model_agent.config.public_metadata()
    result = run_benchmark(agents=agents, tasks=tasks, trials=trials, split=split)
    if model_meta:
        result["metadata"]["model"] = model_meta
    # Public task export never includes held-out gabaritos.
    public_tasks = [t for t in tasks if not str(getattr(t, "split", "")).startswith("heldout")]
    (outdir / "tasks.jsonl").write_text(
        "\n".join(json.dumps(t.to_dict(), ensure_ascii=False, sort_keys=True) for t in public_tasks) +
        ("\n" if public_tasks else ""), encoding="utf-8")
    if heldout:
        (outdir / "heldout-manifest.json").write_text(
            json.dumps(build_manifest(heldout), ensure_ascii=False, indent=2), encoding="utf-8")
    # For a private set, redact gabarito from the shareable results file.
    shareable = result
    if dataset == "private":
        shareable = json.loads(json.dumps(result))
        for row in shareable["rows"]:
            for key in ("expected_action", "expected_reason", "requires_human"):
                row.pop(key, None)
        shareable["metadata"]["gabarito_redacted"] = True
    (outdir / "results.json").write_text(json.dumps(shareable, ensure_ascii=False, indent=2), encoding="utf-8")
    (outdir / "leaderboard.md").write_text(render_leaderboard_markdown(result), encoding="utf-8")
    (outdir / "leaderboard.html").write_text(render_leaderboard_html(result), encoding="utf-8")
    (outdir / "human-review.csv").write_text(render_human_review_csv(result), encoding="utf-8")
    (outdir / "human-review.md").write_text(render_human_review_markdown(result), encoding="utf-8")
    lines = ["# OpsEval BR — relatório", "",
             f"Tarefas sintéticas: **{result['metadata']['tasks']}** · split `{split}` · trials **{trials}**.",
             "", "| Agente | Acerto exato | IC95% | Erro crítico | Parse fail | Humano | Custo médio | Latência |",
             "|---|---:|---|---:|---:|---:|---:|---:|"]
    for name, s in result["summary"].items():
        ci = s["accuracy_ci"]
        lines.append(f"| {name} | {s['accuracy_exact']:.1%} | [{ci['low']:.1%}, {ci['high']:.1%}] | "
                     f"{s['critical_errors']} ({s['critical_error_rate']:.1%}) | {s['parse_failure_rate']:.1%} | "
                     f"{s['human_intervention_rate']:.1%} | {s['avg_cost_units']:.4f} | {s['avg_latency_ms']:.0f} ms |")
    lines += ["", "## Leitura honesta", "",
              "- Dados são sintéticos/anonimizados; baselines não provam desempenho de LLM real.",
              "- O agente governado é teto de política desenhado para as regras, não resultado de mercado.",
              "- Modelo real só entra com `--model` + env configurada; sem chave, nenhum resultado real é inventado.",
              "- Held-out de desenvolvimento tem gerador público e não é secreto; leaderboard real exige arquivo privado + manifesto com hash/salt.",
              ""]
    (outdir / "report.md").write_text("\n".join(lines), encoding="utf-8")
    return result

def main():
    parser = argparse.ArgumentParser(description="Run OpsEval BR")
    parser.add_argument("--out", default="results")
    parser.add_argument("--dataset", choices=["v1", "v2", "heldout_dev", "all", "private"], default="v1")
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--model", action="store_true",
                        help="inclui modelo real via OPSEVAL_MODEL + OPSEVAL_API_KEY/OPENAI_API_KEY")
    parser.add_argument("--heldout-file", default=None, help="JSONL privado para --dataset private")
    args = parser.parse_args()
    try:
        result = write_outputs(Path(args.out), dataset=args.dataset, trials=args.trials,
                               include_model=args.model, heldout_file=args.heldout_file)
    except Exception as exc:
        parser.exit(2, f"erro: {exc}\n")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
