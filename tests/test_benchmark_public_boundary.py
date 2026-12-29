import re
import unittest
from pathlib import Path


SECRET_PATTERN = re.compile(
    r"(?i)((?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{16,}|"
    r"(?<![A-Za-z0-9])ghp_[A-Za-z0-9_]{20,}|"
    r"(?<![A-Za-z0-9])github_pat_[A-Za-z0-9_]{20,}|"
    r"BEGIN (RSA|OPENSSH|EC|DSA) PRIVATE KEY)"
)


class BenchmarkPublicBoundaryTests(unittest.TestCase):
    def test_task_identifiers_are_not_misclassified_as_api_keys(self):
        self.assertIsNone(SECRET_PATTERN.search("tas" "k-0123456789abcdef0123456789abcdef"))
        self.assertIsNone(SECRET_PATTERN.search("generated-tas" "k-0123456789abcdef0123456789abcdef"))

    def test_standalone_credential_patterns_are_still_detected(self):
        self.assertIsNotNone(SECRET_PATTERN.search("token=s" "k-0123456789abcdef0123456789"))
        self.assertIsNotNone(SECRET_PATTERN.search("token=gh" "p_0123456789abcdefghijklmnopqrst"))
        self.assertIsNotNone(SECRET_PATTERN.search("token=github" "_pat_0123456789abcdefghijklmnopqrst"))

    def test_workflow_uses_boundary_guard_and_does_not_run_unrelated_fallback(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "dreamco-unified-system.yml").read_text(encoding="utf-8")
        self.assertIn("(?<![A-Za-z0-9])sk-", workflow)
        self.assertIn("(?<![A-Za-z0-9])ghp_", workflow)
        self.assertIn("tools/run_optional_script.py tools/run_500_model_benchmarks.py", workflow)
        self.assertNotIn("--fallback tools/run_everything_now.py", workflow)


if __name__ == "__main__":
    unittest.main()
