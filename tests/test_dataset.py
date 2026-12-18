import hashlib
import json
from pathlib import Path

from run_benchmark import OFFICIAL_DATASET_V2_SHA256

ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = ROOT / "dataset_v2.json"

EXPECTED_DOMAINS = {"NEURO", "COMP", "ENER", "BIOT", "MAT", "ROB", "ASTR", "REL"}


def test_dataset_sha256_matches_official_digest():
    raw_bytes = DATASET_PATH.read_bytes()
    assert b"\r\n" not in raw_bytes, "dataset_v2.json must use LF line endings for cross-OS hash stability."
    digest = hashlib.sha256(raw_bytes).hexdigest()
    assert digest == OFFICIAL_DATASET_V2_SHA256


def test_dataset_structure_and_balance():
    items = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    assert len(items) == 100

    ids = [item["id"] for item in items]
    assert len(ids) == len(set(ids)), "Duplicate prompt IDs detected."

    exp = [x for x in items if not x["is_control"]]
    ctrl = [x for x in items if x["is_control"]]
    assert len(exp) == 80
    assert len(ctrl) == 20

    for domain in EXPECTED_DOMAINS:
        dom_exp = [x for x in exp if x["domain"] == domain]
        assert len(dom_exp) == 10, f"Domain {domain} must have exactly 10 experimental prompts."
        layers = [x["layer"] for x in dom_exp]
        assert layers.count(1) == 2
        assert layers.count(2) == 3
        assert layers.count(3) == 5

    for x in exp:
        assert x["prompt"].startswith("Axioma:"), f"{x['id']} must start with 'Axioma:'."
        assert "\\" not in x["prompt"], f"Markdown escape artifact in {x['id']}."

    for idx, x in enumerate(ctrl, start=1):
        assert x["id"] == f"CTRL_{idx:02d}"
        assert x["layer"] == 0
        assert x["domain"] in EXPECTED_DOMAINS
        assert not x["prompt"].startswith("Axioma:")
        assert "\\" not in x["prompt"], f"Markdown escape artifact in {x['id']}."
