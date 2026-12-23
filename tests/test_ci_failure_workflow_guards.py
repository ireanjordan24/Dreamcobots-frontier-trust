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
        self.assertIn("actions/upload-artifact", text)
        self.assertIn("Upsert one root-cause issue", text)

    def test_failure_watch_captures_zero_job_startup_failures(self):
        text = (ROOT / ".github/workflows/actions-failure-watch.yml").read_text(encoding="utf-8")
        self.assertIn("conclusion == 'startup_failure'", text)
        self.assertIn("workflow-initialization", text)
        self.assertIn("no-jobs", text)
        self.assertIn("HEAD_BRANCH:", text)

    def test_successful_unrelated_run_never_auto_closes_an_incident(self):
        text = (ROOT / ".github/workflows/actions-failure-watch.yml").read_text(encoding="utf-8")
        self.assertNotIn("close-resolved:", text)
        self.assertNotIn("gh issue close", text)

    def test_raw_job_logs_are_not_copied_into_artifacts(self):
        text = (ROOT / ".github/workflows/actions-failure-watch.yml").read_text(encoding="utf-8")
        self.assertNotIn("Download failed job logs", text)
        self.assertNotIn("job-logs", text)
        self.assertIn("failure-evidence/metadata", text)

    def test_dependency_review_workflow_has_balanced_manifest_detection_regex(self):
        workflow = (ROOT / ".github/workflows/dependency-review.yml").read_text(encoding="utf-8")
        self.assertIn('packages.lock.json)$"; then', workflow)
        self.assertIn("requirements[^/]*\\.txt$", workflow)
        self.assertNotIn("packages.lock.json); then", workflow)

    def test_preventive_engineering_workflow_keeps_dependency_review_job_complete(self):
        workflow = (ROOT / ".github/workflows/buddy-preventive-engineering.yml").read_text(encoding="utf-8")
        self.assertEqual(workflow.count("\n  summary:\n"), 1)
        self.assertLess(workflow.index("  dependency_review:"), workflow.index("  summary:"))
        self.assertIn('echo "changed=true" >> "$GITHUB_OUTPUT"', workflow)
        self.assertIn("pip-audit -r", workflow)
        self.assertIn("Record no dependency changes", workflow)

    def test_unified_benchmark_workflow_avoids_unrelated_fallback_and_secret_false_positives(self):
        text = (ROOT / ".github/workflows/dreamco-unified-system.yml").read_text(encoding="utf-8")
        self.assertIn("tools/run_optional_script.py tools/run_500_model_benchmarks.py", text)
        self.assertNotIn("--fallback tools/run_everything_now.py", text)
        self.assertIn("(?<![A-Za-z0-9])sk-", text)
        self.assertIn("(?<![A-Za-z0-9])ghp_", text)
        self.assertIn("(?<![A-Za-z0-9])github_pat_", text)


if __name__ == "__main__":
    unittest.main()
