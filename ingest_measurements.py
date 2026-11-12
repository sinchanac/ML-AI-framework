"""Validate measured campaign JSON records and create the ML dataset."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import pandas as pd

REQUIRED = {"experiment_id","module","fault_type","seed","line_coverage","toggle_coverage","alert_seen","reset_seen","propagation_depth","simulation_time_ms","injection_cycle","fault_duration","fault_magnitude","bit_index","alert_cycle","reset_cycle"}
LABEL_RULE = (
    "high if reset_seen is true or propagation_depth is at least 2; "
    "medium if alert_seen is true; otherwise low"
)
STRUCTURAL = ["source_lines", "port_tokens", "always_ff_blocks", "always_comb_blocks", "assignments", "if_statements", "case_statements", "instance_candidates"]
FAULT_VARIANT = {
    "threshold_offset": 0, "counter_stuck": 1, "reset_timing": 2,
    "data_bit_flip": 0, "integrity_bit_flip": 1, "reset_during_operation": 2,
    "alert_pulse": 0, "escalation_delay": 1, "ack_timing": 2,
}

def label(row: dict) -> str:
    if bool(row["reset_seen"]) or int(row["propagation_depth"]) >= 2: return "high"
    if bool(row["alert_seen"]): return "medium"
    return "low"

def main() -> None:
    parser=argparse.ArgumentParser();parser.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[2]);args=parser.parse_args();project=args.project.resolve()
    raw=project/"rtl_cad/dataset/raw"; files=sorted(raw.glob("*.json"))
    if not files: raise SystemExit("No measured JSON records found. Run a simulator campaign first; do not fabricate labels.")
    rows=[]
    for file in files:
        row=json.loads(file.read_text()); missing=REQUIRED-set(row)
        if missing: raise ValueError(f"{file.name} missing fields: {sorted(missing)}")
        if row.get("measurement_source") != "VERILATOR": raise ValueError(f"{file.name} is not a Verilator measurement record")
        if row.get("status") != "COMPLETED":
            raise ValueError(f"{file.name} does not have completed measurement status")
        row["fault_impact_class"]=label(row)
        row["fault_impact_label_rule"] = LABEL_RULE
        row["label_provenance"] = "Derived from measured Verilator alert/reset/depth observables."
        rows.append(row)
    frame=pd.DataFrame(rows).sort_values("experiment_id")
    frame["fault_variant"] = frame.get("fault_variant", frame["fault_type"].map(FAULT_VARIANT)).fillna(frame["fault_type"].map(FAULT_VARIANT)).astype(int)
    structural = pd.read_csv(project / "rtl_cad/dataset/structural/rtl_structural_features.csv")
    aggregate = structural.groupby("target")[STRUCTURAL].sum().add_prefix("rtl_").reset_index().rename(columns={"target": "module"})
    frame = frame.merge(aggregate, on="module", how="left", validate="many_to_one")
    if frame.filter(regex="^rtl_").isna().any().any():
        raise ValueError("A measured module has no matching extracted OpenTitan RTL features")
    graph_path = project / "rtl_cad/dataset/graph/safety_graph_features.csv"
    hierarchy_path = project / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy_features.csv"
    propagation_path = project / "rtl_cad/dataset/propagation/measured_propagation_events.csv"
    if not graph_path.exists() or not hierarchy_path.exists() or not propagation_path.exists():
        raise SystemExit("Controlled graph, extracted hierarchy, or propagation evidence is missing. Run build_safety_graph.py, extract_rtl_hierarchy.py, and annotate_propagation.py before ingest_measurements.py")
    graph = pd.read_csv(graph_path).rename(columns={"node": "module"})
    graph = graph[graph["node_kind"] == "rtl_target"].drop(columns=["node_kind", "role"])
    frame = frame.merge(graph, on="module", how="left", validate="many_to_one")
    hierarchy = pd.read_csv(hierarchy_path)
    hierarchy = hierarchy[hierarchy["module"].isin(frame["module"].unique())]
    frame = frame.merge(hierarchy, on=["module"], how="left", validate="many_to_one", suffixes=("", "_hierarchy"))
    propagation = pd.read_csv(propagation_path).drop(columns=["source_node", "fault_type", "alert_seen", "reset_seen"])
    frame = frame.merge(propagation, on="experiment_id", how="left", validate="one_to_one")
    if frame["graph_in_degree"].isna().any() or frame["hierarchy_in_degree"].isna().any() or frame["graph_propagation_path"].isna().any():
        raise ValueError("A measured module has no matching controlled graph, extracted hierarchy, or propagation record")
    out=project/"rtl_cad/dataset/processed";out.mkdir(parents=True,exist_ok=True)
    frame.to_csv(out/"measured_fault_dataset.csv",index=False)
    print(f"Created measured dataset with {len(frame)} experiments.")
if __name__ == "__main__": main()
