"""Create a cross-design campaign plan; plans are never labels."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def profile(seed: int) -> dict[str, int]:
    return {"injection_cycle": 3 + (seed % 10), "fault_duration": 1 + (seed % 3), "fault_magnitude": 1 + (seed % 4), "bit_index": (seed * 7) % 32}


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2]); parser.add_argument("--runs-per-fault", type=int, default=12)
    args = parser.parse_args(); project = args.project.resolve()
    scope = json.loads((project / "rtl_cad/final_dissertation/final_scope.json").read_text())
    rows = []
    for target in scope["targets"]:
        for fault_variant, fault_type in enumerate(target["faults"]):
            for seed in range(1, args.runs_per_fault + 1):
                rows.append({
                    "experiment_id": f"final_{target['id']}_{fault_variant}_{seed:02d}", "target": target["id"],
                    "design_family": target["design_family"], "fault_type": fault_type, "fault_variant": fault_variant,
                    "seed": seed, **profile(seed), "campaign_state": target["measurement_state"],
                    "label_policy": "UNMEASURED_PLAN: a completed Verilator record is required before this row may enter an ML training or test dataset.",
                })
    out = project / "rtl_cad/dataset/final/plans"; out.mkdir(parents=True, exist_ok=True)
    with (out / "final_campaign_plan.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    summary = {"planned_experiments": len(rows), "runs_per_fault": args.runs_per_fault, "existing_opentitan_reference_rows": sum(row["campaign_state"] == "MEASURED_EXISTING" for row in rows), "ibex_alu_execution_rows": sum(row["campaign_state"] == "IBEX_ALU_VERILATOR_EXECUTION" for row in rows), "ibex_lsu_execution_rows": sum(row["campaign_state"] == "IBEX_LSU_VERILATOR_EXECUTION" for row in rows), "ibex_csr_execution_rows": sum(row["campaign_state"] == "IBEX_CSR_VERILATOR_EXECUTION" for row in rows), "planned_ibex_rows": sum(row["campaign_state"] == "PLANNED_IBEX" for row in rows), "scope": "Campaign plan only; only completed Verilator records are labels."}
    (out / "final_campaign_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Wrote {len(rows)} final campaign plan rows: {summary['existing_opentitan_reference_rows']} safety-IP rows and {summary['ibex_alu_execution_rows'] + summary['ibex_lsu_execution_rows'] + summary['ibex_csr_execution_rows']} Ibex execution rows.")


if __name__ == "__main__":
    main()
