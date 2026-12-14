from __future__ import annotations
import hashlib, json, os
from pathlib import Path
from .tasks import Task

def canonical_task(task: Task) -> str:
    return json.dumps(task.to_dict(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def task_hash(task: Task, salt: str = "") -> str:
    return hashlib.sha256((salt + "\n" + canonical_task(task)).encode("utf-8")).hexdigest()

def build_manifest(tasks, salt: str | None = None) -> dict:
    """Public manifest: ids/domains/hashes only — no prompt, signals or gabarito.

    Use a secret salt (env OPSEVAL_HELDOUT_SALT) for a truly private set so hashes
    cannot be brute-forced against guessed gabaritos.
    """
    salt = os.environ.get("OPSEVAL_HELDOUT_SALT", "") if salt is None else salt
    entries = [{"id": t.id, "domain": t.domain, "split": t.split, "sha256": task_hash(t, salt)}
               for t in sorted(tasks, key=lambda x: x.id)]
    digest = hashlib.sha256(json.dumps(entries, sort_keys=True).encode("utf-8")).hexdigest()
    return {"benchmark": "OpsEval BR", "manifest_version": "0.2.0", "tasks": len(entries),
            "salted": bool(salt), "manifest_sha256": digest, "entries": entries,
            "note": "Hashes only; gabarito, prompt e sinais não são publicados neste manifesto."}

def load_private_tasks(path: str | Path) -> list[Task]:
    """Load a private held-out JSONL (one Task dict per line). Keep this file out of git."""
    tasks = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        data = json.loads(line)
        data["tags"] = tuple(data.get("tags", ()))
        data.setdefault("split", "heldout_private")
        tasks.append(Task(**data))
    if not tasks:
        raise ValueError("private held-out file has no tasks")
    if len({t.id for t in tasks}) != len(tasks):
        raise ValueError("private held-out task ids must be unique")
    return tasks

def verify_manifest(tasks, manifest: dict, salt: str | None = None) -> bool:
    return build_manifest(tasks, salt=salt)["manifest_sha256"] == manifest.get("manifest_sha256")
