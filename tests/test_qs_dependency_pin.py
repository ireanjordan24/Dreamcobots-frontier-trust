import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_qs_is_pinned_to_the_first_patched_release_for_ghsa_6pq8_jhm2_2vcw():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))

    assert package["overrides"]["qs"] == "6.16.1"
    qs = lock["packages"]["node_modules/qs"]
    assert qs["version"] == "6.16.1"
    assert qs["resolved"] == "https://registry.npmjs.org/qs/-/qs-6.16.1.tgz"
    assert qs["integrity"] == "sha512-5Px6J7rfHBAGUhNQ3es4YzcOdBBw0SDcVtThJml4RdnKw4tKs2epA0kPZ+K8X+WiHktT93RHVcQ/3ym5aTCgtg=="
