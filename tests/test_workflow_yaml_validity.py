import unittest
from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


class WorkflowYamlValidityTests(unittest.TestCase):
    def test_every_workflow_parses_and_declares_triggers_and_jobs(self):
        files = sorted([*WORKFLOWS.glob("*.yml"), *WORKFLOWS.glob("*.yaml")])
        self.assertTrue(files)
        for path in files:
            with self.subTest(workflow=path.name):
                document = yaml.safe_load(path.read_text(encoding="utf-8"))
                self.assertIsInstance(document, dict)
                # YAML 1.1 reads the bare key ``on`` as the boolean True.
                self.assertTrue("on" in document or True in document)
                self.assertTrue(document.get("jobs"))


if __name__ == "__main__":
    unittest.main()
