"""Write a short transparent report for a viva or dissertation appendix."""
from __future__ import annotations

import argparse, json
from pathlib import Path
import pandas as pd

def main() -> None:
    parser=argparse.ArgumentParser();parser.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[2]);args=parser.parse_args();root=args.project.resolve()
    data_path=root/'rtl_cad/dataset/processed/measured_fault_dataset.csv'
    metrics_path=root/'rtl_cad/results/ml/metrics.json'
    if not data_path.exists() or not metrics_path.exists(): raise SystemExit('Run ingest_measurements.py and train_models.py first.')
    data=pd.read_csv(data_path);metrics=json.loads(metrics_path.read_text())
    report=root/'rtl_cad/results/experiment_summary.md';report.parent.mkdir(parents=True,exist_ok=True)
    outcomes=data.groupby(['module','fault_impact_class']).size().rename('runs').reset_index()
    outcome_lines=['| Module | Observed impact class | Runs |','|---|---|---|']
    outcome_lines += [f"| {row.module} | {row.fault_impact_class} | {row.runs} |" for row in outcomes.itertuples(index=False)]
    graph_path=root/'rtl_cad/dataset/graph/safety_graph_edges.csv'
    hierarchy_path=root/'rtl_cad/dataset/hierarchy/rtl_module_hierarchy_edges.csv'
    propagation_path=root/'rtl_cad/dataset/propagation/measured_propagation_events.csv'
    recommendation_path=root/'rtl_cad/results/recommendations/safety_mechanism_recommendations.csv'
    propagation_summary_path=root/'rtl_cad/results/propagation/propagation_observability_summary.csv'
    comparison_path=root/'rtl_cad/results/ml_comparison/model_comparison.csv'
    validation_path=root/'rtl_cad/results/ml_validation/leave_one_module_out_metrics.csv'
    validation_metadata_path=root/'rtl_cad/results/ml_validation/validation_metadata.json'
    graph_edges=len(pd.read_csv(graph_path)) if graph_path.exists() else 0
    hierarchy_edges=len(pd.read_csv(hierarchy_path)) if hierarchy_path.exists() else 0
    propagation_records=len(pd.read_csv(propagation_path)) if propagation_path.exists() else 0
    recommendation_records=len(pd.read_csv(recommendation_path)) if recommendation_path.exists() else 0
    propagation_groups=len(pd.read_csv(propagation_summary_path)) if propagation_summary_path.exists() else 0
    comparison_records=len(pd.read_csv(comparison_path)) if comparison_path.exists() else 0
    validation_records=len(pd.read_csv(validation_path)) if validation_path.exists() else 0
    validation_folds=json.loads(validation_metadata_path.read_text()).get('folds', 0) if validation_metadata_path.exists() else 0
    report.write_text('\n'.join([
        '# RTL CAD ML Experiment Summary','',
        '## Evidence generated',f'- Completed Verilator benchmark runs: {len(data)}',f'- Targets: {", ".join(sorted(data.module.unique()))}',f'- Mean measured line coverage: {data.line_coverage.mean():.2f}%',f'- Mean simulation runtime: {data.simulation_time_ms.mean():.2f} ms','',
        '## Observed outcomes',*outcome_lines,'',
        '## Graph and propagation evidence',f'- Typed controlled-harness graph edges: {graph_edges}',f'- Selected-corpus direct-instantiation hierarchy edges: {hierarchy_edges}',f'- Propagation records annotated from measured alert and reset observables: {propagation_records}',f'- Propagation observability source/fault groups: {propagation_groups}',f'- Candidate safety-mechanism recommendations: {recommendation_records}','',
        '## ML evaluation',f'- Model: {metrics.get("model", "Random Forest baseline")}',f'- Held-out target: {", ".join(metrics["held_out_modules"])}',f'- Coverage prediction MAE: {metrics["coverage_mae"]:.3f}',f'- Common-split ML model/task comparisons: {comparison_records}',f'- Cross-module leave-one-module-out validation: {validation_folds} folds and {validation_records} fold/model task records','',
        '## Scope statement','These results come from a controlled open-source Verilator research harness. They demonstrate reproducible campaign execution, controlled graph construction, selected-corpus static hierarchy extraction, propagation annotation, candidate safety-mechanism recommendation, coverage collection, dataset generation and ML evaluation. The safety graph is a controlled-harness mapping, while the hierarchy is a lexical direct-instantiation scan of selected RTL; neither is an extracted OpenTitan top-level netlist. The results do not claim complete OpenTitan IP functional verification, ISO 26262 compliance or certification, or sign-off coverage.',
    ]))
    print(f'Wrote {report}')
if __name__=='__main__': main()
