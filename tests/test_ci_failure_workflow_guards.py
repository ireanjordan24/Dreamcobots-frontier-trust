from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CiFailureWorkflowGuardTests(unittest.TestCase):
    def test_core_health_regenerates_fleet_e2e_before_checking(self):
        text = (ROOT / ".github/workflows/dreamco-core-health.yml").read_text(encoding="utf-8")
        generate = "node --import tsx tools/run_bot_fleet_e2e.ts"
        check = "npm run buddy:fleet:e2e"
        self.assertIn(generate, text)
        self.assertIn(check, text)
        self.assertLess(text.index(generate), text.index(check))

    def test_failure_watch_keeps_artifact_capture_when_issues_are_disabled(self):
        text = (ROOT / ".github/workflows/actions-failure-watch.yml").read_text(encoding="utf-8")
        self.assertIn("if: github.event.repository.has_issues == true", text)
        self.assertIn("close-resolved:", text)
        self.assertIn("actions/upload-artifact", text)
        self.assertIn("Upsert one root-cause issue", text)


if __name__ == "__main__":
    unittest.main()
