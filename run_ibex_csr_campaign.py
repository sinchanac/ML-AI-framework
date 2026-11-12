"""Run the controlled Verilator campaign for pinned upstream Ibex CSR RTL."""
from __future__ import annotations
import argparse, csv, json, re, shutil, subprocess, time
from pathlib import Path

MEASUREMENT_RE = re.compile(r"MEASUREMENT\s+alert_seen=(\d+)\s+reset_seen=(\d+)\s+propagation_depth=(\d+)\s+observed_toggle_events=(\d+)\s+injection_cycle=(\d+)\s+fault_duration=(\d+)\s+fault_magnitude=(\d+)\s+bit_index=(\d+)\s+alert_cycle=(-?\d+)\s+reset_cycle=(-?\d+)")
FAULT_IDS = {"csr_state_corruption": 0, "exception_masking": 1, "interrupt_ack_delay": 2}

def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]: return subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
def coverage(info: Path) -> float:
    rows=[line for line in info.read_text(errors="replace").splitlines() if line.startswith("DA:")]
    if not rows: raise ValueError(f"No LCOV line data in {info}")
    return round(100*sum(int(line.rsplit(",",1)[1])>0 for line in rows)/len(rows),3)
def build(root: Path) -> Path:
    verilator=shutil.which("verilator")
    if not verilator: raise SystemExit("Verilator is required. Install it with: brew install verilator")
    build_dir=root/"rtl_cad/build/ibex_csr_campaign"; binary=build_dir/"Vibex_csr_campaign_tb"
    names=["external/ibex/rtl/ibex_pkg.sv","external/ibex/rtl/ibex_cheriot_pkg.sv","external/ibex/rtl/ibex_csr.sv","external/ibex/rtl/ibex_counter.sv","external/ibex/rtl/ibex_cs_registers.sv","rtl_cad/benchmarks/ibex_csr_campaign_tb.sv"]
    sources=[root/name for name in names]
    if not binary.exists() or any(source.stat().st_mtime>binary.stat().st_mtime for source in sources):
        build_dir.mkdir(parents=True,exist_ok=True)
        output=run([verilator,"--binary","--timing","--trace","--coverage","--top-module","ibex_csr_campaign_tb","--Mdir",str(build_dir),f"-I{root/'external/ibex/vendor/lowrisc_ip/ip/prim/rtl'}",*map(str,sources)],root)
        (build_dir/"compile.log").write_text(output.stdout)
    return binary
def main() -> None:
    parser=argparse.ArgumentParser();parser.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[2]);parser.add_argument("--limit",type=int);parser.add_argument("--force",action="store_true");args=parser.parse_args();root=args.project.resolve()
    coverage_tool=shutil.which("verilator_coverage")
    if not coverage_tool: raise SystemExit("verilator_coverage is required with Verilator.")
    binary=build(root)
    with (root/"rtl_cad/dataset/final/plans/final_campaign_plan.csv").open() as handle: rows=[row for row in csv.DictReader(handle) if row["target"]=="ibex_cs_registers"]
    if args.limit is not None: rows=rows[:args.limit]
    raw=root/"rtl_cad/dataset/final/raw"; cov=root/"rtl_cad/results/final/coverage"; waves=root/"rtl_cad/results/final/waves"
    for directory in [raw,cov,waves]: directory.mkdir(parents=True,exist_ok=True)
    for row in rows:
        output=raw/f"{row['experiment_id']}.json"
        if output.exists() and not args.force: print(f"Skipping existing {row['experiment_id']}");continue
        dat=cov/f"{row['experiment_id']}.dat"; vcd=waves/f"{row['experiment_id']}.vcd";start=time.perf_counter()
        execution=run([str(binary),f"+FAULT={FAULT_IDS[row['fault_type']]}",f"+SEED={row['seed']}",f"+verilator+coverage+file+{dat}"],root)
        default=root/"ibex_csr_default.vcd"
        if default.exists(): default.replace(vcd)
        match=MEASUREMENT_RE.search(execution.stdout)
        if not match: raise RuntimeError(f"No measurement for {row['experiment_id']}:\n{execution.stdout}")
        info=dat.with_suffix(".info");run([coverage_tool,"--write-info",str(info),str(dat)],root)
        alert,reset,depth,toggles,injection,duration,magnitude,bit,alert_cycle,reset_cycle=map(int,match.groups())
        measured={**row,"module":"ibex_cs_registers","status":"COMPLETED","label_policy":"ELIGIBLE_AFTER_VALIDATION: completed Verilator evidence record for the controlled multi-target dataset.","measurement_source":"VERILATOR_IBEX_CSR","line_coverage":coverage(info),"toggle_coverage":toggles,"alert_seen":bool(alert),"reset_seen":bool(reset),"propagation_depth":depth,"injection_cycle":injection,"fault_duration":duration,"fault_magnitude":magnitude,"bit_index":bit,"alert_cycle":alert_cycle,"reset_cycle":reset_cycle,"simulation_time_ms":round((time.perf_counter()-start)*1000,3),"coverage_file":str(dat),"waveform_file":str(vcd),"benchmark_scope":"controlled_harness_instantiating_pinned_upstream_ibex_cs_registers_rtl","measurement_provenance":"Verilator executed the pinned upstream Ibex CSR block with harness-boundary control-state, exception and interrupt fault injection; VCD and coverage evidence were written."}
        output.write_text(json.dumps(measured,indent=2)+"\n");print(f"Measured {row['experiment_id']}: {measured['line_coverage']}% line coverage")
if __name__=="__main__": main()
