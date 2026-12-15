from tools.branch_health_daily import sanitize_public_report


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def test_public_branch_health_report_redacts_legacy_provider_labels_recursively():
    source = {
        "branches": [
            {"name": "copilot/compare-Replit-github-systems", "sha": "abc123"},
            {"name": "copilot/integrate-Replit-files", "sha": "def456"},
            {"name": "replit-migration", "sha": "ghi789"},
        ],
        "conflictActions": [{"title": "Replit migration branch", "detail": "Needs human review"}],
    }

    safe = sanitize_public_report(source)

    assert "replit" not in "\n".join(_strings(safe)).lower()
    assert safe["branches"][0]["name"] == "copilot/compare-external-builder-github-systems"
    assert safe["branches"][1]["name"] == "copilot/integrate-external-builder-files"
    assert safe["branches"][2]["name"] == "external-builder-migration"
    assert safe["conflictActions"][0]["title"] == "external-builder migration branch"
    assert safe["publicRedactions"]["legacyProviderMentions"] == 4
    assert source["branches"][0]["name"] == "copilot/compare-Replit-github-systems"
