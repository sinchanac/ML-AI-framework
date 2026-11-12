"""Create a validated combined OpenTitan + measured-Ibex research dataset."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


def label(row: dict) -> str:
    if bool(row["reset_seen"]) or int(row["propagation_depth"]) >= 2: return "high"
    if bool(row["alert_seen"]): return "medium"
    return "low"


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); project = args.project.resolve()
    existing_path = project / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    if not existing_path.exists(): raise SystemExit("Existing measured OpenTitan dataset is required. Run the original ingestion workflow first.")
    existing = pd.read_csv(existing_path).copy(); existing["design_family"] = "opentitan"; existing["measurement_family"] = "VERILATOR_OPENTITAN_CONTROLLED_HARNESS"
    raw_dir = project / "rtl_cad/dataset/final/raw"; files = sorted(raw_dir.glob("final_ibex_*.json"))
    if not files: raise SystemExit("No completed Ibex records found. Run an Ibex Verilator adapter first.")
    ibex_rows = []
    for file in files:
        row = json.loads(file.read_text())
        required = {"experiment_id", "module", "fault_type", "line_coverage", "toggle_coverage", "alert_seen", "reset_seen", "propagation_depth", "injection_cycle", "fault_duration", "fault_magnitude", "bit_index", "measurement_source", "status"}
        missing = required - set(row)
        if missing or row["status"] != "COMPLETED" or row["measurement_source"] not in {"VERILATOR_IBEX_ALU", "VERILATOR_IBEX_LSU", "VERILATOR_IBEX_CSR"}:
            raise ValueError(f"Invalid Ibex record {file.name}; missing={sorted(missing)}")
        row["fault_variant"] = int(row["fault_variant"]); row["fault_impact_class"] = label(row)
        row["fault_impact_label_rule"] = "high if reset_seen or propagation_depth >= 2; medium if alert_seen; otherwise low"
        row["label_provenance"] = "Derived from completed Verilator Ibex controlled-harness observables."
        row["measurement_family"] = row["measurement_source"] + "_CONTROLLED_HARNESS"
        ibex_rows.append(row)
    ibex = pd.DataFrame(ibex_rows)
    structural = pd.read_csv(project / "rtl_cad/dataset/final/structural/final_rtl_target_features.csv")
    structural = structural[structural["target"].isin(ibex.module.unique())].rename(columns={column: f"rtl_{column}" for column in ["source_lines", "port_tokens", "always_ff_blocks", "always_comb_blocks", "assignments", "if_statements", "case_statements", "instance_candidates"]})
    structural = structural.rename(columns={"target": "module"})
    ibex = ibex.merge(structural[["module", *[column for column in structural.columns if column.startswith("rtl_")]]], on="module", validate="many_to_one")
    graph = pd.read_csv(project / "rtl_cad/dataset/final/graph/final_safety_graph_features.csv").rename(columns={"target": "module"})
    ibex = ibex.merge(graph[["module", "graph_in_degree", "graph_out_degree", "graph_safe_state_distance", "graph_reaches_safe_state"]], on="module", validate="many_to_one")
    # These are selected upstream Ibex modules, not a full elaborated core hierarchy.
    for column in ["hierarchy_in_degree", "hierarchy_out_degree", "hierarchy_ancestor_count", "hierarchy_descendant_count", "hierarchy_weak_component_size"]: ibex[column] = 0
    combined = pd.concat([existing, ibex], ignore_index=True, sort=False)
    out = project / "rtl_cad/dataset/final/processed"; out.mkdir(parents=True, exist_ok=True)
    combined.to_csv(out / "combined_measured_fault_dataset.csv", index=False)
    by_module = ibex.groupby("module").size().to_dict()
    (out / "combined_dataset_metadata.json").write_text(json.dumps({"rows": len(combined), "open_titan_rows": len(existing), "ibex_measured_rows_by_module": by_module, "scope": "Combined controlled research dataset. Existing OpenTitan and measured Ibex records retain separate measurement provenance; no unmeasured Ibex plan rows are included."}, indent=2) + "\n")
    print(f"Created final combined measured dataset: {len(existing)} OpenTitan + {len(ibex)} Ibex = {len(combined)} rows.")


if __name__ == "__main__":
    main()
