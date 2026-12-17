from pathlib import Path

from tools import issue_intelligence


def test_issue_intelligence_does_not_call_issue_endpoints_when_disabled(monkeypatch):
    monkeypatch.setenv("GITHUB_REPOSITORY", "owner/repository")
    monkeypatch.setenv("RUN_ID", "12345")
    calls = []

    def fake_gh_api(path, method="GET", payload=None):
        calls.append((path, method))
        return {"has_issues": False}

    monkeypatch.setattr(issue_intelligence, "gh_api", fake_gh_api)
    issue_intelligence.main()

    assert calls == [("repos/owner/repository", "GET")]


def test_issue_intelligence_workflow_parses_colon_labels_without_splitting_names():
    root = Path(__file__).resolve().parents[1]
    workflow = (root / ".github" / "workflows" / "issue-intelligence.yml").read_text(encoding="utf-8")
    assert "IFS='|' read -r name color description" in workflow
    assert "'severity:high|D73A4A|High severity CI issue'" in workflow
    assert "github.event.repository.has_issues == true" in workflow
    assert "github.event.repository.has_issues != true" in workflow
