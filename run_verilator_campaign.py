"""Run controlled open-source Verilator experiments and write measured JSON records."""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

TARGET_IDS = {"aon_timer": 0, "sram_ctrl": 1, "alert_handler": 2}
FAULT_IDS = {
    "aon_timer": {"threshold_offset": 1, "counter_stuck": 2, "reset_timing": 0},
    "sram_ctrl": {"data_bit_flip": 0, "integrity_bit_flip": 1, "reset_during_operation": 2},
    "alert_handler": {"alert_pulse": 0, "escalation_delay": 1, "ack_timing": 2},
}
MEASUREMENT_RE = re.compile(
    r"MEASUREMENT\s+alert_seen=(\d+)\s+reset_seen=(\d+)\s+propagation_depth=(\d+)\s+observed_toggle_events=(\d+)"
    r"\s+injection_cycle=(\d+)\s+fault_duration=(\d+)\s+fault_magnitude=(\d+)\s+bit_index=(\d+)"
    r"\s+alert_cycle=(-?\d+)\s+reset_cycle=(-?\d+)"
)


def lcov_line_coverage(info_path: Path) -> float:
    hits = total = 0
    for line in info_path.read_text(errors="replace").splitlines():
        if line.startswith("DA:"):
            total += 1
            hits += int(line.rsplit(",", 1)[1]) > 0
    if not total:
        raise ValueError(f"No line coverage records in {info_path}")
    return round(100.0 * hits / total, 3)


def run(command: list[str], *, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)


def ensure_binary(project: Path) -> Path:
    verilator = shutil.which("verilator")
    if not verilator:
        raise SystemExit("Verilator is not installed. Run: brew install verilator yosys gtkwave")
    build = project / "rtl_cad/build/safety_campaign"
    binary = build / "Vsafety_campaign_tb"
    source = project / "rtl_cad/benchmarks/safety_campaign_tb.sv"
    if not binary.exists() or binary.stat().st_mtime < source.stat().st_mtime:
        build.mkdir(parents=True, exist_ok=True)
        result = run([verilator, "--binary", "--timing", "--trace", "--coverage", "--top-module", "safety_campaign_tb", "--Mdir", str(build), str(source)], cwd=project)
        (build / "compile.log").write_text(result.stdout)
    return binary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--limit", type=int, default=None, help="Run only the first N planned experiments.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing measurement records.")
    args = parser.parse_args(); project = args.project.resolve()
    coverage_tool = shutil.which("verilator_coverage")
    if not coverage_tool:
        raise SystemExit("verilator_coverage is not installed. Reinstall Verilator with Homebrew.")
    binary = ensure_binary(project)
    with (project / "rtl_cad/dataset/plans/campaign_plan.csv").open() as handle:
        rows = list(csv.DictReader(handle))
    if args.limit is not None: rows = rows[:args.limit]
    raw_dir = project / "rtl_cad/dataset/raw"; raw_dir.mkdir(parents=True, exist_ok=True)
    coverage_dir = project / "rtl_cad/results/coverage"; coverage_dir.mkdir(parents=True, exist_ok=True)
    wave_dir = project / "rtl_cad/results/waves"; wave_dir.mkdir(parents=True, exist_ok=True)
    for row in rows:
        output = raw_dir / f"{row['experiment_id']}.json"
        if output.exists() and not args.force:
            print(f"Skipping existing {row['experiment_id']}"); continue
        coverage = coverage_dir / f"{row['experiment_id']}.dat"
        wave = wave_dir / f"{row['experiment_id']}.vcd"
        start = time.perf_counter()
        result = run([str(binary), f"+TARGET={TARGET_IDS[row['module']]}", f"+FAULT={FAULT_IDS[row['module']][row['fault_type']]}", f"+SEED={row['seed']}", f"+VCD={wave}", f"+verilator+coverage+file+{coverage}"], cwd=project)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
        match = MEASUREMENT_RE.search(result.stdout)
        if not match: raise RuntimeError(f"No measurement line for {row['experiment_id']}:\n{result.stdout}")
        info = coverage.with_suffix(".info")
        run([coverage_tool, "--write-info", str(info), str(coverage)], cwd=project)
        alert, reset, depth, toggles, injection_cycle, fault_duration, fault_magnitude, bit_index, alert_cycle, reset_cycle = map(int, match.groups())
        measurement = {
            **row, "status": "COMPLETED", "fault_variant": FAULT_IDS[row['module']][row['fault_type']], "line_coverage": lcov_line_coverage(info), "toggle_coverage": toggles,
            "alert_seen": bool(alert), "reset_seen": bool(reset), "propagation_depth": depth,
            "injection_cycle": injection_cycle, "fault_duration": fault_duration,
            "fault_magnitude": fault_magnitude, "bit_index": bit_index,
            "alert_cycle": alert_cycle, "reset_cycle": reset_cycle,
            "simulation_time_ms": elapsed_ms, "measurement_source": "VERILATOR",
            "benchmark_scope": "controlled_open_source_research_harness", "coverage_file": str(coverage), "waveform_file": str(wave),
            "measurement_provenance": "Verilator process completed successfully; coverage and waveform files were written.",
        }
        output.write_text(json.dumps(measurement, indent=2))
        print(f"Measured {row['experiment_id']}: {measurement['line_coverage']}% line coverage")


if __name__ == "__main__":
    main()
