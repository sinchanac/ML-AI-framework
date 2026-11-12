"""Verify completed Verilator records and repair legacy planned status metadata."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    project = args.project.resolve()
    raw_dir = project / "rtl_cad/dataset/raw"
    records = sorted(raw_dir.glob("*.json"))
    if not records:
        raise SystemExit("No raw measurement records found.")

    repaired = 0
    for path in records:
        record = json.loads(path.read_text())
        if record.get("measurement_source") != "VERILATOR":
            raise ValueError(f"{path.name} is not a Verilator record")
        for field in ("coverage_file", "waveform_file"):
            evidence = Path(record.get(field, ""))
            if not evidence.is_file():
                raise ValueError(f"{path.name} has missing {field}: {evidence}")
        changed = record.get("status") != "COMPLETED" or "measurement_provenance" not in record
        record["status"] = "COMPLETED"
        record["measurement_provenance"] = (
            "Verified legacy measurement: Verilator record has associated coverage and waveform evidence."
        )
        if changed:
            repaired += 1
            if not args.dry_run:
                path.write_text(json.dumps(record, indent=2) + "\n")
    action = "Would verify" if args.dry_run else "Verified"
    print(f"{action} {len(records)} Verilator records; repaired metadata on {repaired} records.")


if __name__ == "__main__":
    main()
