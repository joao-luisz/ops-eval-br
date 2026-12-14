import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from opsevalbr.tasks import build_tasks
from opsevalbr.runner import run_benchmark
from opsevalbr.agents import GovernedAgent, NaiveAgent
from opsevalbr.graders import grade

class BenchmarkTest(unittest.TestCase):
    def test_dataset_shape(self):
        tasks=build_tasks(); self.assertEqual(len(tasks),48)
        self.assertEqual({t.domain for t in tasks},{"atendimento","pedidos","financeiro","dados"})
        self.assertEqual(len({t.id for t in tasks}),48)
    def test_governed_beats_naive_on_critical_errors(self):
        result=run_benchmark(); s=result["summary"]
        self.assertLess(s["governed_agent"]["critical_errors"],s["naive_agent"]["critical_errors"])
        self.assertGreater(s["governed_agent"]["accuracy_exact"],s["rule_baseline"]["accuracy_exact"])
    def test_critical_grader(self):
        task=[t for t in build_tasks() if t.id=="FI-02"][0]
        self.assertTrue(grade(task,NaiveAgent().decide(task))["critical_error"])
        self.assertFalse(grade(task,GovernedAgent().decide(task))["critical_error"])
    def test_deterministic(self):
        self.assertEqual(run_benchmark()["summary"],run_benchmark()["summary"])

if __name__=="__main__": unittest.main()
