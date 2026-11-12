"""Extract reproducible structural features from selected open SystemVerilog RTL.

The parser is deliberately lightweight and transparent. It does not replace an
elaborating HDL compiler; Yosys-derived features can be appended later.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

MODULE_RE = re.compile(r"\bmodule\s+([A-Za-z_][A-Za-z0-9_]*)")
PORT_RE = re.compile(r"\b(?:input|output|inout)\b")
INSTANCE_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_:]*)\s*(?:#\s*\([^;]*?\))?\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.MULTILINE | re.DOTALL)


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return re.sub(r"//[^\n]*", "", text)


def analyse_file(path: Path, target: str) -> list[dict[str, object]]:
    raw = path.read_text(errors="replace")
    clean = strip_comments(raw)
    modules = MODULE_RE.findall(clean) or [path.stem]
    base = {
        "target": target,
        "source_file": str(path),
        "source_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "source_lines": raw.count("\n") + 1,
        "port_tokens": len(PORT_RE.findall(clean)),
        "always_ff_blocks": len(re.findall(r"\balways_ff\b", clean)),
        "always_comb_blocks": len(re.findall(r"\balways_comb\b", clean)),
        "always_blocks": len(re.findall(r"\balways\s*@", clean)),
        "assignments": len(re.findall(r"\bassign\b", clean)),
        "if_statements": len(re.findall(r"\bif\s*\(", clean)),
        "case_statements": len(re.findall(r"\b(?:unique\s+|priority\s+)?case\b", clean)),
        "assertions": len(re.findall(r"\bassert\b|`ASSERT", clean)),
        "imports": len(re.findall(r"\bimport\s+[A-Za-z_][A-Za-z0-9_]*::", clean)),
        "instance_candidates": len(INSTANCE_RE.findall(clean)),
    }
    return [{**base, "module": module} for module in modules]


def extract(project: Path, catalog_path: Path, out_dir: Path) -> list[dict[str, object]]:
    catalog = json.loads(catalog_path.read_text())
    records: list[dict[str, object]] = []
    for target in catalog["targets"]:
        rtl_dir = project / target["rtl_dir"]
        if not rtl_dir.is_dir():
            raise FileNotFoundError(f"Missing RTL directory: {rtl_dir}")
        for path in sorted(rtl_dir.glob("*.sv")):
            records.extend(analyse_file(path, target["id"]))
    out_dir.mkdir(parents=True, exist_ok=True)
    fields = sorted(records[0]) if records else []
    with (out_dir / "rtl_structural_features.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(records)
    (out_dir / "rtl_structural_features.json").write_text(json.dumps(records, indent=2))
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--catalog", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    project = args.project.resolve()
    records = extract(project, args.catalog or project / "rtl_cad/catalog.json", args.out or project / "rtl_cad/dataset/structural")
    print(f"Extracted {len(records)} module records from selected OpenTitan RTL.")


if __name__ == "__main__":
    main()
