from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tools import build_dream_systems


class BuildDreamSystemsTests(unittest.TestCase):
    def test_builder_generates_importable_orchestrator_and_runs_catalog(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            app_bots = root / "App_bots"
            systems = root / "systems"
            app_bots.mkdir()
            (app_bots / "Payments.json").write_text(
                json.dumps({"bots": [{"id": "buddy-payments"}]}), encoding="utf-8"
            )

            with (
                mock.patch.object(build_dream_systems, "ROOT", root),
                mock.patch.object(build_dream_systems, "APP_BOTS", app_bots),
                mock.patch.object(build_dream_systems, "SYSTEMS", systems),
                mock.patch.object(sys, "argv", ["build_dream_systems.py", "--mode", "all"]),
            ):
                self.assertEqual(build_dream_systems.main(), 0)

            package = systems / "DreamPayments"
            generated = package / "system_orchestrator.py"
            source = generated.read_text(encoding="utf-8")
            compile(source, str(generated), "exec")
            self.assertIn("System orchestrator for DreamPayments", source)

            namespace = {
                "__file__": str(generated),
                "__name__": "generated_dream_system_test",
            }
            exec(compile(source, str(generated), "exec"), namespace)
            orchestrator = namespace["SystemOrchestrator"]()
            self.assertEqual(orchestrator.list_bots(), [{"id": "buddy-payments"}])
            self.assertEqual(
                orchestrator.run_all({"kind": "dry-run"})["task"],
                {"kind": "dry-run"},
            )
            self.assertEqual(orchestrator.run_all()["task"], {})


if __name__ == "__main__":
    unittest.main()
