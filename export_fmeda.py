"""Export a vendor-neutral, review-required FMEDA candidate CSV.

The output is intentionally not a VC FSM import file. Map its columns to the
licensed VC FSM version's approved template after safety-engineer review.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import networkx as nx

from graph.build_graph import load_soc_graph
from safety.validate import load_and_validate


COLUMNS = [
    "block_id", "block_type", "rtl_reference", "asil_target", "failure_mode",
    "sm_code", "sm_category", "sm_status", "mechanism_rationale", "evidence",
    "propagation_targets", "diagnostic_coverage_claim", "coverage_status",
    "review_status", "source_revision",
]


def export_fmeda_candidate(input_path: str | Path, output_path: str | Path) -> Path:
    data = load_and_validate(input_path)
    graph = load_soc_graph(input_path)
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    source_revision = data["metadata"].get("source_revision", "UNPINNED")

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        for node in data["nodes"]:
            targets = sorted(nx.descendants(graph, node["id"]))
            coverage = node.get("diagnostic_coverage_claim")
            for failure_mode in node["failure_modes"]:
                for mechanism in node["safety_mechanisms"]:
                    writer.writerow(
                        {
                            "block_id": node["id"],
                            "block_type": node["type"],
                            "rtl_reference": node["rtl_reference"],
                            "asil_target": node["asil_target"],
                            "failure_mode": failure_mode,
                            "sm_code": mechanism["code"],
                            "sm_category": mechanism["category"],
                            "sm_status": mechanism["status"],
                            "mechanism_rationale": mechanism["rationale"],
                            "evidence": mechanism["evidence"],
                            "propagation_targets": ";".join(targets),
                            "diagnostic_coverage_claim": "" if coverage is None else coverage,
                            "coverage_status": "UNVERIFIED" if coverage is None else "CLAIMED_REQUIRES_REVIEW",
                            "review_status": node.get("review_status", "requires_safety_engineer_review"),
                            "source_revision": source_revision,
                        }
                    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a safety scope and export candidate FMEDA rows.")
    parser.add_argument("--input", default="data/opentitan_safety_scope.json")
    parser.add_argument("--output", default="outputs/fmeda_candidate.csv")
    args = parser.parse_args()
    output = export_fmeda_candidate(args.input, args.output)
    print(f"Validated safety scope and wrote: {output}")


if __name__ == "__main__":
    main()
