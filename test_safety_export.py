import csv
from pathlib import Path

from safety.export_fmeda import export_fmeda_candidate
from safety.validate import load_and_validate


PROJECT = Path(__file__).resolve().parents[1]
SCOPE = PROJECT / "data" / "opentitan_safety_scope.json"


def test_opentitan_scope_validates():
    data = load_and_validate(SCOPE)
    assert len(data["nodes"]) == 7


def test_export_requires_review_and_does_not_invent_coverage(tmp_path: Path):
    output = export_fmeda_candidate(SCOPE, tmp_path / "fmeda.csv")
    with output.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert rows
    assert {row["coverage_status"] for row in rows} == {"UNVERIFIED"}
    assert {row["review_status"] for row in rows} == {"requires_safety_engineer_review"}
