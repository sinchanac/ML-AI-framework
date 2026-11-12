"""Create an explainable queue for bottom-up safety-analysis activities.

The queue combines declared criticality, graph connectivity, propagation reach,
static analysis complexity and *only where available* held-out ML evidence.
For planned Ibex rows, ML evidence is intentionally left unavailable rather than
invented.  They receive a structural pre-measurement priority.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def normalize(series: pd.Series) -> pd.Series:
    series = series.astype(float)
    spread = series.max() - series.min()
    return pd.Series(0.0, index=series.index) if spread == 0 else (series - series.min()) / spread


def oof_evidence(project: Path) -> pd.DataFrame:
    final_path = project / "rtl_cad/results/final/ml/final_oof_predictions.csv"
    path = final_path if final_path.exists() else project / "rtl_cad/results/ml_validation/oof_predictions.csv"
    if not path.exists():
        return pd.DataFrame(columns=["target", "fault_type", "ml_high_probability", "ml_evidence_state"])
    oof = pd.read_csv(path)
    oof["predicted_high_probability"] = pd.to_numeric(oof["predicted_high_probability"], errors="coerce")
    output = oof.groupby(["module", "fault_type"], as_index=False).agg(ml_high_probability=("predicted_high_probability", "mean"))
    output = output.rename(columns={"module": "target"})
    output["ml_evidence_state"] = "OUT_OF_FOLD_MEASURED_CROSS_DESIGN" if path == final_path else "OUT_OF_FOLD_MEASURED_OPENTITAN"
    return output


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); project = args.project.resolve()
    scope = json.loads((project / "rtl_cad/final_dissertation/final_scope.json").read_text())
    plan = pd.read_csv(project / "rtl_cad/dataset/final/plans/final_campaign_plan.csv")
    target_features = pd.read_csv(project / "rtl_cad/dataset/final/structural/final_rtl_target_features.csv")
    graph = pd.read_csv(project / "rtl_cad/dataset/final/graph/final_safety_graph_features.csv")
    target_faults = plan.groupby(["target", "design_family", "fault_type", "campaign_state"], as_index=False).agg(planned_runs=("experiment_id", "count"))
    data = target_faults.merge(target_features, on=["target", "design_family"], validate="many_to_one").merge(graph, on="target", validate="many_to_one").merge(oof_evidence(project), on=["target", "fault_type"], how="left", validate="one_to_one")
    data["ml_evidence_state"] = data["ml_evidence_state"].fillna("NOT_AVAILABLE_PENDING_MEASUREMENT")
    data["static_complexity"] = data[["source_lines", "always_ff_blocks", "always_comb_blocks", "if_statements", "case_statements", "instance_candidates"]].sum(axis=1)
    data["connectivity_score"] = normalize(data["graph_betweenness"] + data["graph_in_degree"] + data["graph_out_degree"])
    data["propagation_impact_score"] = normalize(data["graph_propagation_reach"] + data["graph_reaches_safe_state"])
    data["analysis_complexity_score"] = normalize(data["static_complexity"])
    data["structural_priority_score"] = (0.25 * data["criticality"] + 0.20 * data["connectivity_score"] + 0.20 * data["propagation_impact_score"] + 0.15 * data["analysis_complexity_score"]) / 0.80
    data["evidence_enriched_priority_score"] = data["structural_priority_score"]
    measured = data["ml_high_probability"].notna()
    data.loc[measured, "evidence_enriched_priority_score"] = (
        0.25 * data.loc[measured, "criticality"] + 0.20 * data.loc[measured, "connectivity_score"] + 0.20 * data.loc[measured, "propagation_impact_score"] + 0.15 * data.loc[measured, "analysis_complexity_score"] + 0.20 * data.loc[measured, "ml_high_probability"]
    )
    data["priority_basis"] = data["ml_evidence_state"].where(measured, "STRUCTURAL_PRE_MEASUREMENT_PRIORITY")
    data["recommended_action"] = data.apply(lambda row: "Run Ibex controlled Verilator adapter and collect independent measurement labels" if row["campaign_state"] == "PLANNED_IBEX" else "Review measured OOF risk, propagation evidence and candidate mechanism", axis=1)
    data["priority_scope"] = "Research triage only. Scores do not replace HARA, ASIL decomposition, FMEDA, verification planning, or engineering safety judgement."
    data = data.sort_values(["evidence_enriched_priority_score", "target", "fault_type"], ascending=[False, True, True], ignore_index=True)
    data.insert(0, "analysis_rank", range(1, len(data) + 1))
    out = project / "rtl_cad/results/final/prioritisation"; out.mkdir(parents=True, exist_ok=True)
    data.to_csv(out / "safety_analysis_activity_queue.csv", index=False)
    experiment_queue = plan.merge(data[["target", "fault_type", "analysis_rank", "structural_priority_score", "evidence_enriched_priority_score", "priority_basis", "recommended_action"]], on=["target", "fault_type"], validate="many_to_one").sort_values(["analysis_rank", "seed"])
    experiment_queue.to_csv(out / "safety_analysis_experiment_queue.csv", index=False)
    (out / "priority_method.json").write_text(json.dumps({"weights": scope["priority_weights"], "structural_formula": "Normalised criticality, graph connectivity, propagation impact and static analysis complexity; rescaled from 0.80 to 1.00.", "evidence_enriched_formula": "0.25 criticality + 0.20 connectivity + 0.20 propagation impact + 0.15 complexity + 0.20 held-out ML high-impact probability. Used only where OOF measured evidence exists.", "scope": "AI-assisted research prioritisation; not a safety decision or certification result."}, indent=2) + "\n")
    print(f"Created {len(data)} activity groups and {len(experiment_queue)} ordered experiment rows. ML evidence available for {int(measured.sum())} groups.")


if __name__ == "__main__":
    main()
