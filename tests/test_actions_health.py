import json
import unittest
from pathlib import Path

from tools.audit_actions_health import MAX_MAJOR, OUT_JSON, PUBLIC_JSON, main


class ActionsHealthAuditTest(unittest.TestCase):
    def test_current_official_action_baseline_is_recognized(self) -> None:
        self.assertEqual(MAX_MAJOR["actions/checkout"], 7)
        self.assertEqual(MAX_MAJOR["actions/upload-pages-artifact"], 5)

    def test_owner_pr_refreshes_canonical_calculator_and_learning_graph_outputs(self) -> None:
        workflow = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "actions-health.yml").read_text(encoding="utf-8")
        self.assertIn("python3 tools/generate_buddy_bot_calculators.py", workflow)
        self.assertIn("python3 tools/build_buddy_learning_os_connection_graph.py", workflow)
        self.assertIn("config/generated/bot_calculators.json", workflow)
        self.assertIn("website/data/bot-calculators.json", workflow)
        self.assertIn("config/generated/buddy-learning-os-connections.json", workflow)
        self.assertIn("website/data/buddy-learning-os-connections.json", workflow)

    def test_owner_pr_evidence_push_rebases_and_never_force_pushes(self) -> None:
        workflow = (Path(__file__).resolve().parents[1] / ".github" / "workflows" / "actions-health.yml").read_text(encoding="utf-8")
        self.assertIn("for attempt in 1 2 3", workflow)
        self.assertIn('git rebase "origin/${HEAD_BRANCH}"', workflow)
        self.assertIn('git push origin "HEAD:${HEAD_BRANCH}"', workflow)
        self.assertNotIn("git push --force", workflow)

    def test_actions_prospectus_matches_the_current_health_inventory(self) -> None:
        self.assertEqual(main(), 0)
        root = Path(__file__).resolve().parents[1]
        health = json.loads((root / "config/generated/actions-health-report.json").read_text(encoding="utf-8"))
        prospectus = json.loads((root / "config/generated/actions-prospectus.json").read_text(encoding="utf-8"))
        public_prospectus = json.loads((root / "website/data/actions-prospectus.json").read_text(encoding="utf-8"))
        self.assertEqual(prospectus["summary"]["workflows"], health["workflow_count"])
        self.assertEqual(len(prospectus["workflows"]), health["workflow_count"])
        self.assertEqual(public_prospectus["workflow_count"], health["workflow_count"])
        self.assertEqual(public_prospectus["schema"], prospectus["schema"])

    def test_all_workflows_pass_the_static_health_gate(self) -> None:
        result = main()
        report = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        blockers = [
            f"{item['workflow']}: {error}"
            for item in report["findings"]
            for error in item.get("errors", [])
        ]
        self.assertEqual(result, 0, "Static Actions blockers:\n" + "\n".join(blockers))
        self.assertEqual(report["critical_error_count"], 0)
        self.assertEqual(report["warning_count"], 0)
        self.assertEqual(report["schema"], "dreamco.actions_health.v2")
        self.assertEqual(report["summary"]["static_passing_workflows"], report["workflow_count"])
        self.assertEqual(report["summary"]["runtime_unknown_workflows"], report["workflow_count"])
        self.assertTrue(all(item["what_happens"] for item in report["findings"]))
        self.assertTrue(all(item["goal"] for item in report["findings"]))
        self.assertTrue(all(item["runtime_status"] == "unknown_until_run_evidence_loaded" for item in report["findings"]))
        public_report = json.loads(PUBLIC_JSON.read_text(encoding="utf-8"))
        self.assertEqual(public_report, report)
        self.assertEqual(len(report["findings"]), report["workflow_count"])
        self.assertTrue(all(len(item["upgrades"]) >= 3 for item in report["findings"]))
        self.assertTrue(all(item["github_url"].startswith("https://github.com/DreamCo-Technologies/Dreamcobots/actions/workflows/") for item in report["findings"]))


if __name__ == "__main__":
    unittest.main()
