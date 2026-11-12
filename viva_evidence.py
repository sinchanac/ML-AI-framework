"""Create a concise, locally viewable evidence pack for a dissertation viva."""
from __future__ import annotations

import argparse
import base64
import html
import json
from pathlib import Path

import pandas as pd


def relative(path: Path, start: Path) -> str:
    """Return a browser-safe relative link for a project artefact."""
    return Path(__import__("os").path.relpath(path, start=start)).as_posix()


def inline_png(path: Path) -> str:
    """Embed a graph so Safari can open the dashboard from a local file.

    Safari may block relative local-image requests from a ``file://`` page.
    A data URI keeps the entire viva pack in one portable HTML artefact.
    """
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def value(row: dict[str, object], key: str) -> str:
    item = row.get(key, "not recorded")
    if isinstance(item, float):
        return f"{item:.3f}"
    return str(item)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a viva-ready dashboard and print one traceable experiment."
    )
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--experiment", default="alert_handler_073", help="Completed experiment ID to demonstrate.")
    parser.add_argument("--no-dashboard", action="store_true", help="Print terminal evidence without regenerating the HTML dashboard.")
    args = parser.parse_args()
    root = args.project.resolve()
    raw_dir = root / "rtl_cad/dataset/raw"
    processed_path = root / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    propagation_path = root / "rtl_cad/dataset/propagation/measured_propagation_events.csv"
    recommendation_path = root / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv"
    hierarchy_path = root / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy.json"
    metrics_path = root / "rtl_cad/results/ml/metrics.json"
    comparison_path = root / "rtl_cad/results/ml_comparison/model_comparison.csv"
    propagation_summary_path = root / "rtl_cad/results/propagation/propagation_observability_summary.csv"
    validation_path = root / "rtl_cad/results/ml_validation/leave_one_module_out_metrics.csv"
    validation_metadata_path = root / "rtl_cad/results/ml_validation/validation_metadata.json"
    safety_evidence_path = root / "rtl_cad/results/safety_case/safety_analysis_evidence_matrix.csv"
    readiness_path = root / "rtl_cad/results/midsem/midsem_readiness.json"
    required = [processed_path, propagation_path, recommendation_path, hierarchy_path, metrics_path, comparison_path, propagation_summary_path, validation_path, validation_metadata_path, safety_evidence_path, readiness_path]
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("Missing viva evidence: " + ", ".join(missing))

    raw_path = raw_dir / f"{args.experiment}.json"
    if not raw_path.is_file():
        available = sorted(path.stem for path in raw_dir.glob("*.json"))
        raise SystemExit(f"Experiment {args.experiment!r} not found. Try one of: {', '.join(available[:6])}")
    raw = json.loads(raw_path.read_text())
    processed = pd.read_csv(processed_path)
    propagation = pd.read_csv(propagation_path)
    recommendations = pd.read_csv(recommendation_path)
    hierarchy = json.loads(hierarchy_path.read_text())
    metrics = json.loads(metrics_path.read_text())
    comparison = pd.read_csv(comparison_path)
    propagation_summary = pd.read_csv(propagation_summary_path)
    validation = pd.read_csv(validation_path)
    validation_metadata = json.loads(validation_metadata_path.read_text())
    readiness = json.loads(readiness_path.read_text())

    processed_row = processed.loc[processed["experiment_id"] == args.experiment]
    propagation_row = propagation.loc[propagation["experiment_id"] == args.experiment]
    recommendation_rows = recommendations.loc[recommendations["experiment_id"] == args.experiment]
    if processed_row.empty or propagation_row.empty or recommendation_rows.empty:
        raise SystemExit("The selected raw experiment is not linked to every downstream evidence stage.")
    processed_data = processed_row.iloc[0].to_dict()
    propagation_data = propagation_row.iloc[0].to_dict()
    recommendation_data = recommendation_rows.iloc[0].to_dict()

    print("VIVA EVIDENCE READY")
    print(f"Readiness: {readiness['status']}")
    print(f"Completed Verilator measurements: {len(processed)}")
    print(f"Propagation annotations: {len(propagation)}")
    print(f"Candidate recommendations: {len(recommendations)}")
    print(f"Selected RTL hierarchy: {hierarchy['node_count']} nodes, {hierarchy['edge_count']} direct edges")
    print(f"Held-out module: {', '.join(metrics['held_out_modules'])}; coverage MAE: {metrics['coverage_mae']:.3f} pp")
    print(f"ML comparison results: {len(comparison)}; propagation source/fault groups: {len(propagation_summary)}")
    print(f"Cross-module ML validation: {validation_metadata['folds']} folds; {len(validation)} fold/model task records")
    print("\nTRACEABLE EXPERIMENT")
    print(f"Experiment: {args.experiment}")
    print(f"Target/fault: {raw['module']} / {raw['fault_type']}; seed={raw['seed']}")
    print(f"Measured line coverage: {raw['line_coverage']}%; alert={raw['alert_seen']}; reset={raw['reset_seen']}")
    print(f"Impact label: {processed_data['fault_impact_class']}")
    print(f"Propagation path: {propagation_data['graph_propagation_path']}")
    print(f"Candidate mechanism: {recommendation_data['mechanism_id']}")
    print(f"Waveform: {raw['waveform_file']}")
    print(f"Coverage evidence: {raw['coverage_file']}")

    if args.no_dashboard:
        return

    out = root / "rtl_cad/results/viva"
    out.mkdir(parents=True, exist_ok=True)
    figures = root / "rtl_cad/results/figures"
    figure_specs = [
        ("dissertation_execution_block_diagram.png", "Executed architecture and file interfaces"),
        ("controlled_safety_graph.png", "Controlled safety graph for propagation interpretation"),
        ("selected_rtl_hierarchy.png", "Selected RTL hierarchy used as topology features"),
        ("measured_campaign_dashboard.png", "Completed campaign evidence"),
        ("propagation_observability_profile.png", "Propagation observability"),
        ("propagation_observability_priority.png", "Propagation observability priority"),
        ("held_out_coverage_regression.png", "Held-out coverage regression validation"),
        ("ml_model_comparison.png", "ML baseline comparison"),
        ("leave_one_module_out_validation.png", "Cross-module ML validation"),
        ("rf_feature_ablation.png", "Feature-ablation analysis"),
        ("rf_feature_importance.png", "Random Forest explainability"),
        ("safety_analysis_evidence_matrix.png", "ML plus propagation safety-evidence matrix"),
        ("candidate_safety_mechanisms.png", "Candidate mechanism output"),
    ]
    cards = "".join(
        f'<div class="metric"><strong>{html.escape(label)}</strong><span>{html.escape(text)}</span></div>'
        for label, text in [
            ("Readiness", str(readiness["status"])),
            ("RTL hierarchy", f"{hierarchy['node_count']} nodes / {hierarchy['edge_count']} direct edges"),
            ("Measured runs", str(len(processed))),
            ("Propagation records", str(len(propagation))),
            ("Candidate recommendations", str(len(recommendations))),
            ("Held-out coverage MAE", f"{metrics['coverage_mae']:.3f} percentage points"),
            ("ML comparisons", f"{len(comparison)} model/task results"),
            ("Propagation groups", str(len(propagation_summary))),
            ("Cross-module ML", f"{validation_metadata['folds']} held-out-module folds"),
        ]
    )
    trace_rows = "".join(
        f"<tr><th>{html.escape(label)}</th><td>{html.escape(text)}</td></tr>"
        for label, text in [
            ("Experiment", args.experiment),
            ("Target and fault", f"{raw['module']} / {raw['fault_type']} / seed {raw['seed']}"),
            ("Measured observables", f"coverage {raw['line_coverage']}%; alert {raw['alert_seen']}; reset {raw['reset_seen']}"),
            ("Impact label", value(processed_data, "fault_impact_class")),
            ("Propagation path", value(propagation_data, "graph_propagation_path")),
            ("Candidate mechanism", value(recommendation_data, "mechanism_id")),
            ("Raw measurement", str(raw_path.relative_to(root))),
            ("Waveform", str(Path(raw["waveform_file"]).relative_to(root))),
            ("Coverage", str(Path(raw["coverage_file"]).relative_to(root))),
        ]
    )
    figure_html = "".join(
        f'<figure><img src="{inline_png(figures / filename)}" alt="{html.escape(caption)}">'
        f"<figcaption>{html.escape(caption)}</figcaption></figure>"
        for filename, caption in figure_specs if (figures / filename).is_file()
    )
    dashboard = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>RTL CAD ML Viva Evidence Pack</title>
<style>
body {{font-family: Arial, sans-serif; margin: 34px auto; max-width: 1120px; color: #172B4D; line-height: 1.45}}
h1 {{margin-bottom: 4px}} h2 {{margin-top: 36px; border-bottom: 2px solid #2E75B6; padding-bottom: 6px}}
.scope {{color:#4A5568}} .grid {{display:grid; grid-template-columns: repeat(3, 1fr); gap:14px}}
.metric {{border:1px solid #B8C7D9; border-radius:8px; padding:15px; background:#F5F9FD}} .metric strong,.metric span {{display:block}} .metric span {{font-size:1.2em; margin-top:5px}}
table {{border-collapse:collapse; width:100%}} th,td {{border:1px solid #CBD5E0; text-align:left; padding:9px; vertical-align:top}} th {{width:30%; background:#EAF2F8}}
figure {{margin:24px 0; padding:14px; border:1px solid #D7E2EE; border-radius:8px}} img {{max-width:100%; display:block; margin:auto}} figcaption {{text-align:center; margin-top:8px; font-weight:bold}}
code {{background:#F1F5F9; padding:2px 5px}} .steps li {{margin:8px 0}}
</style></head><body>
<h1>RTL CAD ML Viva Evidence Pack</h1><p class="scope">Controlled research prototype. OpenTitan is a reference RTL corpus. This evidence does not claim ISO 26262 compliance, automotive certification, or a complete SoC netlist.</p>
<h2>Current evidence</h2><div class="grid">{cards}</div>
<h2>Live traceable experiment</h2><p>This table gives a reviewer one auditable path from simulator-generated measurement to propagation annotation and a candidate mechanism.</p><table>{trace_rows}</table>
<h2>How to demonstrate in the viva</h2><ol class="steps"><li>Run <code>python rtl_cad/scripts/viva_evidence.py --experiment {html.escape(args.experiment)}</code> in the VS Code terminal.</li><li>Open this dashboard and explain the architecture, then the traceable experiment.</li><li>Open the linked VCD waveform in a compatible waveform viewer if requested.</li><li>Run <code>python rtl_cad/scripts/validate_midsem_evidence.py</code> and <code>pytest -q</code> to show consistency checks.</li></ol>
<h2>Generated graphs</h2>{figure_html}
</body></html>"""
    # Keep the historical filename for the validation workflow, and emit a
    # distinct self-contained name so Safari cannot retain an older page that
    # used blocked relative image paths.
    output = out / "viva_evidence_dashboard.html"
    portable_output = out / "viva_evidence_pack_self_contained.html"
    output.write_text(dashboard, encoding="utf-8")
    portable_output.write_text(dashboard, encoding="utf-8")
    print(f"\nDashboard written: {portable_output}")


if __name__ == "__main__":
    main()
