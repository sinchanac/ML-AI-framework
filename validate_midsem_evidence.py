"""Check that the mid-semester evidence package is internally consistent."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


def check(name: str, condition: bool, detail: str) -> dict[str, object]:
    return {"name": name, "passed": bool(condition), "detail": detail}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--expected-measurements", type=int, default=108)
    args = parser.parse_args()
    project = args.project.resolve()
    raw_dir = project / "rtl_cad/dataset/raw"
    processed_path = project / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    midsem = project / "rtl_cad/results/midsem"
    required = [
        midsem / "environment.json",
        midsem / "evidence_manifest.json",
        midsem / "sample_trace.json",
        midsem / "evidence_snapshot.md",
        project / "rtl_cad/results/ml/metrics.json",
        project / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv",
        project / "rtl_cad/results/propagation/propagation_observability_summary.csv",
        project / "rtl_cad/results/ml_comparison/model_comparison.csv",
        project / "rtl_cad/results/ml_validation/leave_one_module_out_metrics.csv",
        project / "rtl_cad/results/ml_validation/feature_ablation_metrics.csv",
        project / "rtl_cad/results/ml_validation/oof_predictions.csv",
        project / "rtl_cad/results/safety_case/safety_analysis_evidence_matrix.csv",
        project / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy.json",
        project / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy_features.csv",
        project / "rtl_cad/results/figures/controlled_safety_graph.png",
        project / "rtl_cad/results/figures/selected_rtl_hierarchy.png",
        project / "rtl_cad/results/figures/execution_architecture.png",
        project / "rtl_cad/results/figures/held_out_confusion_matrix.png",
        project / "rtl_cad/results/figures/dissertation_execution_block_diagram.png",
        project / "rtl_cad/results/figures/measured_campaign_dashboard.png",
        project / "rtl_cad/results/figures/held_out_coverage_regression.png",
        project / "rtl_cad/results/figures/propagation_observability_priority.png",
        project / "rtl_cad/results/figures/ml_model_comparison.png",
        project / "rtl_cad/results/figures/leave_one_module_out_validation.png",
        project / "rtl_cad/results/figures/rf_feature_ablation.png",
        project / "rtl_cad/results/figures/rf_feature_importance.png",
        project / "rtl_cad/results/figures/safety_analysis_evidence_matrix.png",
        project / "rtl_cad/results/viva/viva_evidence_dashboard.html",
    ]
    checks = [check("required artefacts", all(path.is_file() for path in required), "All mid-semester report artefacts exist.")]
    records = [json.loads(path.read_text()) for path in sorted(raw_dir.glob("*.json"))]
    checks.append(check("measurement count", len(records) == args.expected_measurements, f"Found {len(records)} raw measurements."))
    completed = [record for record in records if record.get("status") == "COMPLETED"]
    checks.append(check("completed status", len(completed) == len(records), f"Completed records: {len(completed)}/{len(records)}."))
    evidence_ok = all(
        Path(record.get(field, "")).is_file()
        for record in records
        for field in ("coverage_file", "waveform_file")
    )
    checks.append(check("measurement evidence", evidence_ok, "Every measurement references existing coverage and waveform files."))
    if processed_path.is_file():
        dataset = pd.read_csv(processed_path)
        labels_ok = {"fault_impact_class", "fault_impact_label_rule", "label_provenance"}.issubset(dataset.columns)
        checks.append(check("label provenance", labels_ok, "Processed dataset contains the impact label and its rule/provenance."))
        checks.append(check("processed count", len(dataset) == len(records), f"Processed rows: {len(dataset)}."))
        hierarchy_columns = {
            "hierarchy_in_degree", "hierarchy_out_degree", "hierarchy_ancestor_count",
            "hierarchy_descendant_count", "hierarchy_weak_component_size",
        }
        checks.append(check(
            "hierarchy features merged",
            hierarchy_columns.issubset(dataset.columns),
            "Processed dataset contains selected-RTL hierarchy topology features.",
        ))
    else:
        checks.extend([
            check("label provenance", False, "Processed dataset is missing."),
            check("processed count", False, "Processed dataset is missing."),
            check("hierarchy features merged", False, "Processed dataset is missing."),
        ])
    hierarchy_path = project / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy.json"
    if hierarchy_path.is_file():
        hierarchy = json.loads(hierarchy_path.read_text())
        checks.append(check(
            "selected RTL hierarchy",
            hierarchy.get("node_count", 0) >= 3 and hierarchy.get("edge_count", 0) >= 1,
            f"Selected-corpus hierarchy: {hierarchy.get('node_count', 0)} nodes and {hierarchy.get('edge_count', 0)} direct edges.",
        ))
    else:
        checks.append(check("selected RTL hierarchy", False, "Hierarchy JSON is missing."))
    result = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "PASS" if all(item["passed"] for item in checks) else "FAIL",
        "scope": "Evidence integrity check for a controlled research prototype. It is not a safety-certification assessment.",
        "checks": checks,
    }
    output = midsem / "midsem_readiness.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Mid-semester evidence readiness: {result['status']}")
    for item in checks:
        mark = "PASS" if item["passed"] else "FAIL"
        print(f"[{mark}] {item['name']}: {item['detail']}")
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
