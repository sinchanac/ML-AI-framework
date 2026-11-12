"""Build a reproducible campaign plan without pretending it is measured data."""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path

FAULTS = {
    "aon_timer": ["threshold_offset", "counter_stuck", "reset_timing"],
    "sram_ctrl": ["data_bit_flip", "integrity_bit_flip", "reset_during_operation"],
    "alert_handler": ["alert_pulse", "escalation_delay", "ack_timing"],
}

def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2]); parser.add_argument("--runs-per-fault", type=int, default=12)
    args = parser.parse_args(); project = args.project.resolve()
    catalog = json.loads((project / "rtl_cad/catalog.json").read_text())
    out = project / "rtl_cad/dataset/plans"; out.mkdir(parents=True, exist_ok=True)
    rows=[]; experiment=0
    for target in catalog["targets"]:
        for fault_variant, fault in enumerate(FAULTS[target["id"]]):
            for seed in range(1,args.runs_per_fault+1):
                experiment += 1
                rows.append({"experiment_id":f"{target['id']}_{experiment:03d}","module":target["id"],"fault_type":fault,"fault_variant":fault_variant,"seed":seed,"status":"PLANNED","measurement_source":"UNMEASURED"})
    with (out / "campaign_plan.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    print(f"Wrote {len(rows)} planned experiments. These are not ML training labels.")
if __name__ == "__main__": main()
