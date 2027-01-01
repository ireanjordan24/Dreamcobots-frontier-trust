"""Regression tests for the preventive gate and issue-disabled failure sweep."""
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def step_script(filename, name):
    source = (WORKFLOWS / filename).read_text()
    block = source.split("      - name: " + name + "\n", 1)[1]
    script = block.split("        run: |\n", 1)[1]
    return "\n".join(line[10:] for line in script.splitlines()
                     if line.startswith("          ")) + "\n" if "\n      - name:" not in script else "\n".join(
        line[10:] for line in script.split("\n      - name:", 1)[0].splitlines()
        if line.startswith("          ")) + "\n"


class FailureWorkflowContracts(unittest.TestCase):
    def test_preventive_gate_keeps_single_summary_outside_dependency_script(self):
        source = (WORKFLOWS / "buddy-preventive-engineering.yml").read_text()
        self.assertEqual(source.count("\n  summary:\n"), 1)
        script = step_script("buddy-preventive-engineering.yml", "Detect dependency manifest changes")
        self.assertNotIn("summary:", script)
        self.assertIn("requirements", script)
        self.assertIn("changed=true", script)
        self.assertIn("changed=false", script)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fake = root / "git"
            fake.write_text('#!/bin/sh\nprintf "%s\\n" "$CHANGED_FILE"\n')
            fake.chmod(0o755)
            output = root / "output"
            env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}", GITHUB_OUTPUT=str(output))
            rendered = re.sub(r"\$\{\{.*?\}\}", "sha", script)
            for filename, expected in [("requirements-dev.txt", "true"), ("docs/guide.md", "false")]:
                output.write_text("")
                subprocess.run(["bash", "-e", "-c", rendered], env=dict(env, CHANGED_FILE=filename), check=True)
                self.assertEqual(output.read_text().strip(), "changed=" + expected)

    def test_issue_setting_blocks_writes_without_losing_evidence(self):
        script = step_script("actions-failure-sweep.yml", "Open repair issues for uncovered failures")
        for setting, expected_code in [("false", 0), ("true", 0), ("unknown", 1), ("error", 1)]:
            with self.subTest(setting=setting), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "sweep").mkdir()
                evidence = root / "sweep" / "failures.json"
                evidence.write_text(json.dumps([{"id": 42}]))
                cli = root / "gh"
                cli.write_text("""#!/bin/sh
printf '%s\\n' "$*" >> "$CALLS"
case "$1 $2" in
  'api repos/test/repo')
    [ "$ISSUES_SETTING" != error ] || exit 1
    printf '%s\\n' "$ISSUES_SETTING"
    ;;
  'issue list') echo 7 ;;
  *) exit 99 ;;
esac
""")
                cli.chmod(0o755)
                summary = root / "summary"
                summary.write_text("")
                calls = root / "calls"
                env = dict(os.environ, PATH=f"{root}:{os.environ['PATH']}",
                           GITHUB_REPOSITORY="test/repo", GITHUB_STEP_SUMMARY=str(summary),
                           CALLS=str(calls), ISSUES_SETTING=setting)
                result = subprocess.run(["bash", "-c", script], cwd=root, env=env)
                self.assertEqual(result.returncode, expected_code)
                self.assertEqual(json.loads(evidence.read_text()), [{"id": 42}])
                self.assertNotIn("issue create", calls.read_text())
                self.assertEqual("issue list" in calls.read_text(), setting == "true")
                if setting == "false":
                    self.assertIn("Issue filing blocked", summary.read_text())


if __name__ == "__main__":
    unittest.main()
