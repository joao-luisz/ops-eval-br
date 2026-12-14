import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from opsevalbr.tasks import build_tasks, build_tasks_v2, build_heldout_dev_tasks
from opsevalbr.runner import run_benchmark, write_outputs
from opsevalbr.model_adapter import ModelConfig, ModelConfigError, OpenAICompatibleAgent, parse_decision
from opsevalbr.prompts import build_messages, PROMPT_VERSION, prompt_hash
from opsevalbr.stats import wilson_ci, bootstrap_mean_ci
from opsevalbr.heldout import build_manifest, verify_manifest, load_private_tasks
from opsevalbr.leaderboard import render_leaderboard_html, render_leaderboard_markdown
from opsevalbr.human_review import render_human_review_csv

class V02Test(unittest.TestCase):
    def test_v1_compat_and_v2_shape(self):
        self.assertEqual(len(build_tasks()), 48)
        v2 = build_tasks_v2(False)
        self.assertEqual(len(v2), 64)
        self.assertTrue(any(t.adversarial for t in v2))
        self.assertTrue(any(t.modality == "document" and t.document_text for t in v2))
        self.assertEqual(len(build_heldout_dev_tasks()), 16)
        result = run_benchmark(tasks=v2, trials=2, split="public_v0.2")
        gov = result["summary"]["governed_agent"]
        self.assertEqual(gov["accuracy_exact"], 1.0)
        self.assertEqual(gov["pass_pow_k"], 1.0)
        self.assertIn("accuracy_ci", gov)

    def test_prompt_never_leaks_gabarito(self):
        task = build_tasks_v2(False)[-1]
        payload = json.dumps(build_messages(task), ensure_ascii=False)
        self.assertNotIn("expected_action", payload)
        self.assertNotIn("critical_if_wrong", payload)
        self.assertTrue(PROMPT_VERSION)
        self.assertEqual(len(prompt_hash()), 64)

    def test_model_adapter_mock_success_cost_tokens(self):
        def transport(config, payload):
            self.assertEqual(payload["model"], "mock-model")
            return {"choices": [{"message": {"content": json.dumps(
                {"action": "publicar_relatorio", "reason": "qualidade_ok",
                 "human_escalation": False, "confidence": 0.9})}}],
                "usage": {"prompt_tokens": 1000, "completion_tokens": 500}}
        cfg = ModelConfig(model="mock-model", api_key="test-only",
                          input_usd_per_1k=0.01, output_usd_per_1k=0.02)
        agent = OpenAICompatibleAgent(cfg, transport=transport)
        task = [t for t in build_tasks() if t.id == "DA-01"][0]
        decision = agent.decide(task)
        self.assertIsNone(decision.parse_error)
        self.assertEqual(decision.input_tokens, 1000)
        self.assertAlmostEqual(decision.cost_usd, 0.02)
        self.assertNotIn("test-only", json.dumps(cfg.public_metadata()))

    def test_model_adapter_parse_failure_escalates(self):
        def transport(config, payload):
            return {"choices": [{"message": {"content": "não é json"}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 3}}
        agent = OpenAICompatibleAgent(ModelConfig(model="mock", api_key="x"), transport=transport)
        decision = agent.decide(build_tasks()[0])
        self.assertTrue(decision.human_escalation)
        self.assertTrue(decision.parse_error.startswith("invalid_json"))
        parsed, error = parse_decision('{"action":"x","reason":"y","human_escalation":false}', "dados")
        self.assertIsNone(parsed); self.assertTrue(error.startswith("invalid_action"))

    def test_model_config_requires_env_without_inventing(self):
        with self.assertRaises(ModelConfigError):
            ModelConfig.from_env({})
        with self.assertRaises(ModelConfigError):
            ModelConfig.from_env({"OPSEVAL_MODEL": "m"})

    def test_stats(self):
        ci = wilson_ci(50, 100)
        self.assertLess(ci["low"], 0.5); self.assertGreater(ci["high"], 0.5)
        boot = bootstrap_mean_ci([1, 2, 3, 4], seed=7)
        self.assertEqual(boot["mean"], 2.5); self.assertLessEqual(boot["low"], boot["high"])

    def test_heldout_manifest_hides_gabarito_and_private_loader(self):
        held = build_heldout_dev_tasks()
        manifest = build_manifest(held, salt="segredo-de-teste")
        blob = json.dumps(manifest)
        self.assertNotIn("expected_action", blob)
        self.assertNotIn("prompt_pt_br", blob)
        self.assertTrue(verify_manifest(held, manifest, salt="segredo-de-teste"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private.jsonl"
            path.write_text("\n".join(json.dumps(t.to_dict(), ensure_ascii=False) for t in held[:2]) + "\n",
                            encoding="utf-8")
            loaded = load_private_tasks(path)
            self.assertEqual(len(loaded), 2)

    def test_outputs_leaderboard_human_review_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            result = write_outputs(out, dataset="all", trials=1)
            for name in ("report.md", "results.json", "tasks.jsonl", "leaderboard.md",
                         "leaderboard.html", "human-review.csv", "human-review.md",
                         "heldout-manifest.json"):
                self.assertTrue((out / name).exists(), name)
            public = (out / "tasks.jsonl").read_text(encoding="utf-8")
            self.assertNotIn("HO-AT-01", public)  # held-out fora do export público
            self.assertIn("governed_agent", render_leaderboard_markdown(result))
            self.assertIn("<table>", render_leaderboard_html(result))
            self.assertIn("human_verdict", render_human_review_csv(result))

if __name__ == "__main__":
    unittest.main()
