"""Summarise reproducible seed-derived fault profiles and their measurements.

The seed is retained solely as an experiment identifier.  This analysis makes
the physical parameters derived from it explicit, so a reviewer can check that
seeded rows are not duplicated deterministic simulations.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.project.resolve()
    data_path = root / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    if not data_path.exists():
        raise SystemExit("Measured dataset not found. Run ingest_measurements.py first.")
    data = pd.read_csv(data_path)
    required = {"seed", "injection_cycle", "fault_duration", "fault_magnitude", "bit_index", "alert_cycle", "reset_cycle"}
    missing = required - set(data.columns)
    if missing:
        raise SystemExit("Seed-sensitive profile fields missing: " + ", ".join(sorted(missing)))

    data["alert_latency_cycles"] = data["alert_cycle"] - data["injection_cycle"]
    data.loc[data["alert_cycle"] < 0, "alert_latency_cycles"] = pd.NA
    data["reset_latency_cycles"] = data["reset_cycle"] - data["injection_cycle"]
    data.loc[data["reset_cycle"] < 0, "reset_latency_cycles"] = pd.NA

    summary = data.groupby(["module", "fault_type"], as_index=False).agg(
        experiments=("experiment_id", "size"),
        unique_injection_cycles=("injection_cycle", "nunique"),
        unique_durations=("fault_duration", "nunique"),
        unique_magnitudes=("fault_magnitude", "nunique"),
        unique_bit_indices=("bit_index", "nunique"),
        high_rate=("fault_impact_class", lambda values: (values == "high").mean()),
        medium_rate=("fault_impact_class", lambda values: (values == "medium").mean()),
        mean_alert_latency_cycles=("alert_latency_cycles", "mean"),
        mean_reset_latency_cycles=("reset_latency_cycles", "mean"),
        mean_line_coverage=("line_coverage", "mean"),
    )
    profile = data[["experiment_id", "module", "fault_type", "seed", "injection_cycle", "fault_duration", "fault_magnitude", "bit_index", "alert_cycle", "reset_cycle", "alert_seen", "reset_seen", "propagation_depth", "fault_impact_class", "line_coverage", "toggle_coverage"]].copy()
    profile["alert_latency_cycles"] = data["alert_latency_cycles"]
    profile["reset_latency_cycles"] = data["reset_latency_cycles"]
    seed_pairs = profile[profile["seed"].isin([1, 5])].sort_values(["module", "fault_type", "seed"])

    out = root / "rtl_cad/results/seed_sensitivity"
    out.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out / "seed_sensitivity_summary.csv", index=False)
    profile.to_csv(out / "seed_profile_measurements.csv", index=False)
    seed_pairs.to_csv(out / "seed_1_vs_5_trace_table.csv", index=False)
    print(f"Seed sensitivity analysis complete: {len(summary)} fault-family summaries and {len(seed_pairs)} seed-1/seed-5 trace rows.")


if __name__ == "__main__":
    main()
