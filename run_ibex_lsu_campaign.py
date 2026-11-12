"""Run a Verilator-backed controlled campaign on pinned upstream Ibex LSU RTL.

The adapter instantiates ``ibex_load_store_unit`` with an RV32I, no-ECC
configuration.  Faults are introduced on the harness memory boundary only;
the Ibex source is not altered.  Each completed run produces a JSON
measurement, VCD waveform and Verilator coverage data.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

MEASUREMENT_RE = re.compile(r"MEASUREMENT\s+alert_seen=(\d+)\s+reset_seen=(\d+)\s+propagation_depth=(\d+)\s+observed_toggle_events=(\d+)\s+injection_cycle=(\d+)\s+fault_duration=(\d+)\s+fault_magnitude=(\d+)\s+bit_index=(\d+)\s+alert_cycle=(-?\d+)\s+reset_cycle=(-?\d+)")
FAULT_IDS = {"load_data_corruption": 0, "bus_error_masking": 1, "request_stall": 2}


def execute(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)


def line_coverage(info: Path) -> float:
    hits = total = 0
    for line in info.read_text(errors="replace").splitlines():
        if line.startswith("DA:"):
            total += 1; hits += int(line.rsplit(",", 1)[1]) > 0
    if not total: raise ValueError(f"No LCOV line data in {info}")
    return round(100.0 * hits / total, 3)


def build(project: Path) -> Path:
    verilator = shutil.which("verilator")
    if not verilator: raise SystemExit("Verilator is required. Install it with: brew install verilator")
    build_dir = project / "rtl_cad/build/ibex_lsu_campaign"; binary = build_dir / "Vibex_lsu_campaign_tb"
    sources = [project / item for item in [
        "external/ibex/rtl/ibex_pkg.sv", "external/ibex/rtl/ibex_cheriot_pkg.sv",
        "external/ibex/vendor/lowrisc_ip/ip/prim_generic/rtl/prim_buf.sv",
        "external/ibex/vendor/lowrisc_ip/ip/prim/rtl/prim_secded_inv_39_32_dec.sv",
        "external/ibex/vendor/lowrisc_ip/ip/prim/rtl/prim_secded_inv_39_32_enc.sv",
        "external/ibex/rtl/ibex_load_store_unit.sv", "rtl_cad/benchmarks/ibex_lsu_campaign_tb.sv"]]
    if not binary.exists() or any(item.stat().st_mtime > binary.stat().st_mtime for item in sources):
        build_dir.mkdir(parents=True, exist_ok=True)
        command = [verilator, "--binary", "--timing", "--trace", "--coverage", "--top-module", "ibex_lsu_campaign_tb", "--Mdir", str(build_dir),
                   f"-I{project / 'external/ibex/vendor/lowrisc_ip/ip/prim/rtl'}", f"-I{project / 'external/ibex/vendor/lowrisc_ip/dv/sv/dv_utils'}", *map(str, sources)]
        result = execute(command, project); (build_dir / "compile.log").write_text(result.stdout)
    return binary


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2]); parser.add_argument("--limit", type=int); parser.add_argument("--force", action="store_true")
    args = parser.parse_args(); project = args.project.resolve()
    coverage_tool = shutil.which("verilator_coverage")
    if not coverage_tool: raise SystemExit("verilator_coverage is required with Verilator.")
    binary = build(project)
    with (project / "rtl_cad/dataset/final/plans/final_campaign_plan.csv").open() as handle:
        rows = [row for row in csv.DictReader(handle) if row["target"] == "ibex_load_store_unit"]
    if args.limit is not None: rows = rows[:args.limit]
    raw_dir = project / "rtl_cad/dataset/final/raw"; coverage_dir = project / "rtl_cad/results/final/coverage"; wave_dir = project / "rtl_cad/results/final/waves"
    for directory in [raw_dir, coverage_dir, wave_dir]: directory.mkdir(parents=True, exist_ok=True)
    for row in rows:
        output = raw_dir / f"{row['experiment_id']}.json"
        if output.exists() and not args.force:
            print(f"Skipping existing {row['experiment_id']}"); continue
        coverage = coverage_dir / f"{row['experiment_id']}.dat"; waveform = wave_dir / f"{row['experiment_id']}.vcd"; start = time.perf_counter()
        result = execute([str(binary), f"+FAULT={FAULT_IDS[row['fault_type']]}", f"+SEED={row['seed']}", f"+verilator+coverage+file+{coverage}"], project)
        default_wave = project / "ibex_lsu_default.vcd"
        if default_wave.exists(): default_wave.replace(waveform)
        match = MEASUREMENT_RE.search(result.stdout)
        if not match: raise RuntimeError(f"No measurement line for {row['experiment_id']}:\n{result.stdout}")
        info = coverage.with_suffix(".info"); execute([coverage_tool, "--write-info", str(info), str(coverage)], project)
        alert, reset, depth, toggles, injection, duration, magnitude, bit, alert_cycle, reset_cycle = map(int, match.groups())
        measurement = {**row, "module": "ibex_load_store_unit", "status": "COMPLETED", "label_policy": "ELIGIBLE_AFTER_VALIDATION: completed Verilator evidence record for the final-extension dataset.", "measurement_source": "VERILATOR_IBEX_LSU", "line_coverage": line_coverage(info), "toggle_coverage": toggles, "alert_seen": bool(alert), "reset_seen": bool(reset), "propagation_depth": depth, "injection_cycle": injection, "fault_duration": duration, "fault_magnitude": magnitude, "bit_index": bit, "alert_cycle": alert_cycle, "reset_cycle": reset_cycle, "simulation_time_ms": round((time.perf_counter() - start) * 1000, 3), "coverage_file": str(coverage), "waveform_file": str(waveform), "benchmark_scope": "controlled_harness_instantiating_pinned_upstream_ibex_load_store_unit_rtl", "measurement_provenance": "Verilator executed the pinned upstream Ibex LSU with harness-boundary memory-interface fault injection; VCD and coverage evidence were written."}
        output.write_text(json.dumps(measurement, indent=2) + "\n")
        print(f"Measured {row['experiment_id']}: {measurement['line_coverage']}% line coverage")


if __name__ == "__main__": main()
