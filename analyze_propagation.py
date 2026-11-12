"""Derive auditable propagation-risk summaries from measured campaign evidence.

This is an analysis layer over the controlled-harness propagation mapping. It
does not infer a physical OpenTitan netlist path or create training labels.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def risk_index(frame: pd.DataFrame) -> pd.Series:
    """Return a transparent 0--100 observability priority, not an ISO metric."""
    maximum = max(float(frame["mean_toggle_coverage"].max()), 1.0)
    normalised_toggle = frame["mean_toggle_coverage"] / maximum
    return 100 * (0.50 * frame["safe_state_rate"] + 0.25 * frame["reset_rate"]
                  + 0.15 * frame["alert_rate"] + 0.10 * normalised_toggle)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.project.resolve()
    propagation_path = root / "rtl_cad/dataset/propagation/measured_propagation_events.csv"
    dataset_path = root / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    if not propagation_path.exists() or not dataset_path.exists():
        raise SystemExit("Run annotate_propagation.py and ingest_measurements.py before propagation analysis.")

    propagation = pd.read_csv(propagation_path)
    dataset = pd.read_csv(dataset_path)
    fields = ["experiment_id", "line_coverage", "toggle_coverage", "fault_impact_class"]
    events = propagation.merge(dataset[fields], on="experiment_id", how="inner", validate="one_to_one")
    if len(events) != len(propagation):
        raise ValueError("Every propagation annotation must have exactly one processed measurement.")
    events["path_consistent_with_observation"] = (
        (events["reset_seen"].astype(bool) & (events["reaches_safe_state"] == 1))
        | (~events["reset_seen"].astype(bool) & (events["reaches_safe_state"] == 0))
    )
    events["analysis_scope"] = "controlled_harness_observability_only"

    summary = events.groupby(["source_node", "fault_type"], as_index=False).agg(
        experiments=("experiment_id", "size"),
        mean_measured_depth=("measured_propagation_depth", "mean"),
        mean_graph_hops=("graph_propagation_hops", "mean"),
        alert_rate=("alert_seen", "mean"), reset_rate=("reset_seen", "mean"),
        safe_state_rate=("reaches_safe_state", "mean"),
        mean_toggle_coverage=("toggle_coverage", "mean"),
        mean_line_coverage=("line_coverage", "mean"),
        path_consistency_rate=("path_consistent_with_observation", "mean"),
    )
    summary["propagation_observability_priority"] = risk_index(summary).round(3)
    summary["analysis_scope"] = "controlled_harness_observability_only"
    summary = summary.sort_values("propagation_observability_priority", ascending=False)

    transitions: list[dict[str, object]] = []
    for record in events.to_dict("records"):
        nodes = json.loads(record["graph_propagation_path"])
        for source, target in zip(nodes[:-1], nodes[1:]):
            transitions.append({"source": source, "target": target, "experiment_id": record["experiment_id"]})
    transition_frame = pd.DataFrame(transitions)
    transition_summary = (transition_frame.groupby(["source", "target"], as_index=False).size()
                          .rename(columns={"size": "observed_path_count"})
                          if not transition_frame.empty else pd.DataFrame(columns=["source", "target", "observed_path_count"]))

    out = root / "rtl_cad/results/propagation"
    out.mkdir(parents=True, exist_ok=True)
    events.to_csv(out / "enhanced_propagation_events.csv", index=False)
    summary.to_csv(out / "propagation_observability_summary.csv", index=False)
    transition_summary.to_csv(out / "propagation_transition_counts.csv", index=False)
    metadata = {
        "records": int(len(events)), "summary_groups": int(len(summary)), "transition_types": int(len(transition_summary)),
        "priority_formula": "100*(0.50*safe_state_rate + 0.25*reset_rate + 0.15*alert_rate + 0.10*normalised_mean_toggle_coverage)",
        "scope": "Controlled-harness observability analysis. Priority is a research triage indicator, not an ISO 26262 metric or diagnostic-coverage claim.",
    }
    (out / "propagation_analysis_metadata.json").write_text(json.dumps(metadata, indent=2))
    print(f"Enhanced propagation analysis written for {len(events)} measurements and {len(summary)} source/fault groups.")


if __name__ == "__main__":
    main()
