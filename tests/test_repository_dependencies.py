import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from tools.check_repository_dependencies import (
    audit_dependencies,
    declared_python_roots,
    generated_python_roots,
    python_import_locations,
    standard_library_roots,
)


class RepositoryDependencyAuditTest(unittest.TestCase):
    def test_standard_library_discovery_supports_older_python(self) -> None:
        roots = standard_library_roots()
        for module in ("argparse", "json", "pathlib", "sysconfig", "unittest"):
            self.assertIn(module, roots)

    def test_repository_dependency_audit_passes(self) -> None:
        result = audit_dependencies()
        self.assertTrue(result["ok"], result["errors"])

    def test_tool_dependencies_are_declared_without_environment_secrets(self) -> None:
        roots, manifests = declared_python_roots()
        self.assertIn("requirements-tools.txt", manifests)
        self.assertIn("openpyxl", roots)

    def test_generated_runtime_package_is_local_only_when_its_generator_exists(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            self.assertNotIn("runtime", generated_python_roots(root))
            (root / "tools" / "compile_md_bots.py").write_text("# generator\\n", encoding="utf-8")
            self.assertIn("runtime", generated_python_roots(root))


    def test_governed_node_tests_use_failure_visible_reporter(self) -> None:
        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertIn("--test-reporter=spec", package["scripts"]["test:governed"])

    def test_undeclared_import_diagnostic_names_the_source_file(self, tmp_path=None) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "example.py"
            source.write_text("import runtime\\n", encoding="utf-8")
            locations = python_import_locations([source])
            self.assertEqual(locations["runtime"], [str(source)])


class GeneratedSystemPackageSourceTests(unittest.TestCase):
    def test_issue_intelligence_handles_disabled_issues_and_colon_label_names(self):
        root = Path(__file__).resolve().parents[1]
        workflow = (root / ".github" / "workflows" / "issue-intelligence.yml").read_text(encoding="utf-8")
        triage = (root / "tools" / "issue_intelligence.py").read_text(encoding="utf-8")
        self.assertIn("IFS='|' read -r name color description", workflow)
        self.assertIn("github.event.repository.has_issues == true", workflow)
        self.assertIn("github.event.repository.has_issues != true", workflow)
        self.assertIn('repository.get("has_issues") is not True', triage)

    def test_branch_health_workflow_dispatch_contract_is_yaml_compatible(self):
        workflow = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "branch-health-daily.yml"
        source = workflow.read_text(encoding="utf-8")
        self.assertIn('"on":', source)
        self.assertIn("resolve:", source)
        self.assertIn("type: boolean", source)

    def test_generated_system_package_init_is_valid_python(self):
        from tools.build_dream_systems import system_init_source

        source = system_init_source("DreamAffiliate")
        compile(source, "DreamAffiliate/__init__.py", "exec")
        self.assertIn('"""System package for DreamAffiliate."""', source)


if __name__ == "__main__":
    unittest.main()
