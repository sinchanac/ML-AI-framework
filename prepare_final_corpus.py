"""Prepare a version-pinned, cross-design RTL corpus without creating labels.

This stage reads OpenTitan and Ibex source files.  It writes only static,
pre-simulation evidence.  It must never be used to fabricate simulation
outcomes for the planned Ibex experiments.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pandas as pd

MODULE_RE = re.compile(r"\bmodule\s+([A-Za-z_][A-Za-z0-9_]*)")
PORT_RE = re.compile(r"\b(?:input|output|inout)\b")
INSTANCE_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_:]*)\s*(?:#\s*\([^;]*?\))?\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", re.MULTILINE | re.DOTALL)


def strip_comments(text: str) -> str:
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL))


def feature_row(project: Path, target: dict, source: Path) -> dict[str, object]:
    raw = source.read_text(errors="replace")
    clean = strip_comments(raw)
    return {
        "target": target["id"], "design_family": target["design_family"],
        "measurement_state": target["measurement_state"], "source_file": str(source.relative_to(project)),
        "source_sha256": hashlib.sha256(raw.encode()).hexdigest(), "source_lines": raw.count("\n") + 1,
        "port_tokens": len(PORT_RE.findall(clean)), "always_ff_blocks": len(re.findall(r"\balways_ff\b", clean)),
        "always_comb_blocks": len(re.findall(r"\balways_comb\b", clean)), "always_blocks": len(re.findall(r"\balways\s*@", clean)),
        "assignments": len(re.findall(r"\bassign\b", clean)), "if_statements": len(re.findall(r"\bif\s*\(", clean)),
        "case_statements": len(re.findall(r"\b(?:unique\s+|priority\s+)?case\b", clean)),
        "assertions": len(re.findall(r"\bassert\b|`ASSERT", clean)), "imports": len(re.findall(r"\bimport\s+[A-Za-z_][A-Za-z0-9_]*::", clean)),
        "instance_candidates": len(INSTANCE_RE.findall(clean)),
        "module_names": ";".join(MODULE_RE.findall(clean) or [source.stem]),
    }


def sources_for(project: Path, target: dict) -> list[Path]:
    if "source_files" in target:
        return [project / item for item in target["source_files"]]
    return sorted((project / target["source"]).glob("*.sv"))


def git_revision(path: Path) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"], text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "UNAVAILABLE"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--scope", type=Path, default=None)
    args = parser.parse_args(); project = args.project.resolve()
    scope_path = args.scope or project / "rtl_cad/final_dissertation/final_scope.json"
    scope = json.loads(scope_path.read_text())
    records: list[dict[str, object]] = []
    for target in scope["targets"]:
        files = sources_for(project, target)
        if not files or any(not item.is_file() for item in files):
            raise FileNotFoundError(f"Missing source file(s) for {target['id']}: {files}")
        records.extend(feature_row(project, target, source) for source in files)
    out = project / "rtl_cad/dataset/final/structural"; out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(out / "final_rtl_file_features.csv", index=False)
    numeric = ["source_lines", "port_tokens", "always_ff_blocks", "always_comb_blocks", "always_blocks", "assignments", "if_statements", "case_statements", "assertions", "imports", "instance_candidates"]
    aggregate = pd.DataFrame(records).groupby(["target", "design_family", "measurement_state"], as_index=False)[numeric].sum()
    metadata = pd.DataFrame(scope["targets"])[["id", "top_module", "criticality"]].rename(columns={"id": "target"})
    aggregate = aggregate.merge(metadata, on="target", validate="one_to_one")
    aggregate["static_analysis_scope"] = "source-level lexical feature extraction; not an elaborated netlist"
    aggregate.to_csv(out / "final_rtl_target_features.csv", index=False)
    revisions = {name: git_revision(project / source["local_path"]) for name, source in scope["sources"].items()}
    (out / "corpus_provenance.json").write_text(json.dumps({"scope": scope["scope"], "source_revisions": revisions, "records": len(records), "targets": len(aggregate)}, indent=2) + "\n")
    print(f"Prepared final corpus: {len(records)} source-file records across {len(aggregate)} targets.")


if __name__ == "__main__":
    main()
