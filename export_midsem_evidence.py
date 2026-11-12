"""Create a compact, traceable evidence package for the mid-semester report."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    project = args.project.resolve()
    processed_path = project / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    propagation_path = project / "rtl_cad/dataset/propagation/measured_propagation_events.csv"
    metrics_path = project / "rtl_cad/results/ml/metrics.json"
    recommendation_path = project / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv"
    graph_path = project / "rtl_cad/dataset/graph/safety_graph.json"
    hierarchy_path = project / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy.json"
    environment_path = project / "rtl_cad/results/midsem/environment.json"
    propagation_summary_path = project / "rtl_cad/results/propagation/propagation_observability_summary.csv"
    comparison_path = project / "rtl_cad/results/ml_comparison/model_comparison.csv"
    validation_path = project / "rtl_cad/results/ml_validation/leave_one_module_out_metrics.csv"
    validation_metadata_path = project / "rtl_cad/results/ml_validation/validation_metadata.json"
    safety_evidence_path = project / "rtl_cad/results/safety_case/safety_analysis_evidence_matrix.csv"
    required = [processed_path, propagation_path, metrics_path, recommendation_path, graph_path, hierarchy_path, environment_path, propagation_summary_path, comparison_path, validation_path, validation_metadata_path, safety_evidence_path]
    missing = [str(path.relative_to(project)) for path in required if not path.exists()]
    if missing:
        raise SystemExit("Missing mid-semester evidence: " + ", ".join(missing))

    data = pd.read_csv(processed_path)
    propagation = pd.read_csv(propagation_path)
    recommendations = pd.read_csv(recommendation_path)
    metrics = json.loads(metrics_path.read_text())
    hierarchy = json.loads(hierarchy_path.read_text())
    propagation_summary = pd.read_csv(propagation_summary_path)
    comparison = pd.read_csv(comparison_path)
    validation = pd.read_csv(validation_path)
    validation_metadata = json.loads(validation_metadata_path.read_text())
    first = data.sort_values("experiment_id").iloc[0].to_dict()
    sample_propagation = propagation[propagation["experiment_id"] == first["experiment_id"]].iloc[0].to_dict()
    sample_recommendation = recommendations[recommendations["experiment_id"] == first["experiment_id"]].iloc[0].to_dict()

    out = project / "rtl_cad/results/midsem"
    out.mkdir(parents=True, exist_ok=True)
    tracked = required + [Path(first["coverage_file"]), Path(first["waveform_file"])]
    manifest = {
        "scope": "Evidence package for a controlled Verilator research harness. No ISO 26262 compliance or certification claim.",
        "counts": {
            "completed_verilator_measurements": len(data),
            "propagation_records": len(propagation),
            "candidate_recommendations": len(recommendations),
            "propagation_observability_groups": len(propagation_summary),
            "ml_model_task_comparisons": len(comparison),
            "cross_module_validation_records": len(validation),
            "cross_module_validation_folds": validation_metadata["folds"],
            "selected_rtl_hierarchy_nodes": hierarchy["node_count"],
            "selected_rtl_hierarchy_direct_edges": hierarchy["edge_count"],
            "rtl_targets": sorted(data["module"].unique().tolist()),
        },
        "files": [
            {"path": str(path.relative_to(project)), "sha256": digest(path), "bytes": path.stat().st_size}
            for path in tracked
        ],
    }
    (out / "evidence_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    sample = {
        "measurement": first,
        "propagation_annotation": sample_propagation,
        "candidate_recommendation": sample_recommendation,
        "ml_metrics": metrics,
        "ml_comparison": comparison.to_dict("records"),
        "cross_module_validation_metadata": validation_metadata,
    }
    (out / "sample_trace.json").write_text(json.dumps(sample, indent=2, default=str) + "\n")
    report = [
        "# Mid-semester evidence snapshot", "",
        "## Completed implementation", f"- Completed Verilator measurements: {len(data)}",
        f"- Propagation annotations: {len(propagation)}",
        f"- Candidate rule-based recommendations: {len(recommendations)}",
        f"- Selected RTL hierarchy: {hierarchy['node_count']} module nodes and {hierarchy['edge_count']} direct-instantiation edges",
        f"- ML held-out modules: {', '.join(metrics['held_out_modules'])}",
        f"- Coverage regression MAE: {metrics['coverage_mae']:.3f} percentage points", "",
        f"- Propagation observability groups: {len(propagation_summary)}",
        f"- ML model/task comparisons: {len(comparison)}", "",
        f"- Cross-module ML validation: {validation_metadata['folds']} leave-one-module-out folds and {len(validation)} fold/model task records", "",
        "## One traceable experiment", f"- Experiment: `{first['experiment_id']}`",
        f"- Measured fault class: `{first['fault_impact_class']}`",
        f"- Label rule: {first['fault_impact_label_rule']}",
        f"- Propagation path: `{sample_propagation['graph_propagation_path']}`",
        f"- Candidate mechanism: `{sample_recommendation['mechanism_id']}`", "",
        "## Scope", "The fault-propagation graph path is a controlled-harness mapping. The RTL hierarchy is a selected-corpus "
        "static lexical direct-instantiation scan, not an elaborated full-SoC netlist. The ML result is a small controlled baseline. "
        "The package does not establish OpenTitan functional verification, ISO 26262 compliance, or certification.",
    ]
    (out / "evidence_snapshot.md").write_text("\n".join(report) + "\n")
    print(f"Wrote mid-semester evidence package to {out}")


if __name__ == "__main__":
    main()
