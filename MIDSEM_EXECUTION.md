# Mid-semester execution and evidence guide

## Purpose

This guide produces reproducible implementation evidence for the mid-semester report. The work is an ISO 26262-guided research prototype. It does not claim ISO 26262 compliance, certification, sign-off coverage, or OpenTitan IP functional verification.

## One-time evidence repair for existing completed runs

The original campaign plan marks experiments as `PLANNED`. Completed raw JSON records must say `COMPLETED`. The verification script makes that correction only after confirming that each Verilator record has its referenced coverage and waveform file.

```bash
conda activate myproject_mtech
cd /Users/sinchanac/Documents/myproject_mtech
python rtl_cad/scripts/verify_measurement_metadata.py
```

Expected result:

```text
Verified 108 Verilator records; repaired metadata on 108 records.
```

## Rebuild the report evidence

Run these commands in order. They do not fabricate measurements; they process the completed Verilator evidence already in `rtl_cad/dataset/raw/`.

```bash
python rtl_cad/scripts/extract_rtl_hierarchy.py
python rtl_cad/scripts/build_safety_graph.py
python rtl_cad/scripts/annotate_propagation.py
python rtl_cad/scripts/ingest_measurements.py
python rtl_cad/scripts/train_models.py
python rtl_cad/scripts/analyze_propagation.py
python rtl_cad/scripts/compare_ml_models.py
python rtl_cad/scripts/recommend_safety_mechanisms.py
python rtl_cad/scripts/evaluate_ml_protocol.py
python rtl_cad/scripts/visualize_results.py
python rtl_cad/scripts/summarize_experiment.py
python rtl_cad/scripts/capture_environment.py
python rtl_cad/scripts/export_midsem_evidence.py
python rtl_cad/scripts/viva_evidence.py --experiment alert_handler_073
python rtl_cad/scripts/validate_midsem_evidence.py
pytest -q
```

## Files to place in the report annexure

| Evidence | Location | What it proves |
|---|---|---|
| Environment and tool versions | `rtl_cad/results/midsem/environment.json` | Reproducible local execution environment. |
| Evidence manifest | `rtl_cad/results/midsem/evidence_manifest.json` | File hashes and counts for traceability. |
| Example end-to-end trace | `rtl_cad/results/midsem/sample_trace.json` | A measured run linked to propagation and recommendation evidence. |
| Concise evidence statement | `rtl_cad/results/midsem/evidence_snapshot.md` | Current results and scope boundary. |
| Readiness check | `rtl_cad/results/midsem/midsem_readiness.json` | Confirms measurement count, completed status, evidence paths, labels and key artefacts. |
| Raw measurement | `rtl_cad/dataset/raw/aon_timer_001.json` | Measured Verilator outcomes and evidence paths. |
| Processed dataset | `rtl_cad/dataset/processed/measured_fault_dataset.csv` | ML data with label definition and provenance. |
| RTL hierarchy | `rtl_cad/dataset/hierarchy/rtl_module_hierarchy.json` | 19 selected RTL modules and their directly extracted instantiation links. |
| Hierarchy topology features | `rtl_cad/dataset/hierarchy/rtl_module_hierarchy_features.csv` | In/out degree, ancestor/descendant and weak-component features merged into ML data. |
| ML metadata | `rtl_cad/results/ml/metrics.json` | Held-out-module protocol, metrics and leakage control. |
| Propagation enhancement | `rtl_cad/results/propagation/propagation_observability_summary.csv` | Measured alert/reset/safe-state/toggle observability and a transparent research-priority score. |
| ML comparison | `rtl_cad/results/ml_comparison/model_comparison.csv` | Dummy, linear and Random Forest baselines evaluated on the same held-out RTL module. |
| Cross-module ML protocol | `rtl_cad/results/ml_validation/leave_one_module_out_metrics.csv` | Every selected RTL target is held out once, avoiding same-module train/test leakage. |
| Feature ablation and explainability | `rtl_cad/results/ml_validation/feature_ablation_metrics.csv`, `rf_feature_importance.csv` | Tests whether RTL/topology features add value beyond fault coding and records exploratory RF importance. |
| Safety-evidence matrix | `rtl_cad/results/safety_case/safety_analysis_evidence_matrix.csv` | Joins OOF ML predictions with measured propagation and rule-based candidate mechanisms. |
| Figures | `rtl_cad/results/figures/` | Graph, propagation, ML, coverage and recommendation visuals. |
| Architecture diagram | `rtl_cad/results/figures/execution_architecture.png` | Inputs, executed stages, interfaces, generated artefacts, and scope boundary. |
| Viva evidence dashboard | `rtl_cad/results/viva/viva_evidence_dashboard.html` | A locally viewable architecture, metrics, graphs, and one traceable experiment. |

## Viva demonstration sequence

Run the following in the VS Code terminal immediately before a viva. It regenerates a dashboard from the retained evidence and prints one end-to-end experiment trace.

```bash
python rtl_cad/scripts/viva_evidence.py --experiment alert_handler_073
open rtl_cad/results/viva/viva_evidence_dashboard.html
python rtl_cad/scripts/validate_midsem_evidence.py
pytest -q
```

When asked for proof, show the terminal trace first, then the dashboard. For the selected experiment, the raw JSON, VCD waveform, coverage file, processed label, propagation path, and candidate recommendation are all named in one place. Do not describe the controlled safety graph as an extracted full-SoC netlist or the result as an ISO 26262 certification outcome.

## Objective status to report

| Objective | Current evidence | Status |
|---|---|---|
| Static RTL structure and selected-corpus hierarchy graph | 19 module nodes and 10 direct-instantiation edges | Implemented static lexical baseline |
| Controlled safety graph | Typed four-node safety-architecture JSON | Implemented controlled propagation mapping |
| Controlled fault campaign | 108 Verilator JSON, VCD and coverage records | Implemented |
| Failure propagation | 108 annotated graph paths | Implemented controlled mapping |
| ML impact and coverage prediction | Held-out group split and MAE | Implemented baseline |
| Propagation enhancement | Observable-rate/priority and transition-count analysis | Implemented controlled-harness analysis |
| ML comparison | Dummy, Logistic/Ridge and Random Forest comparison on one common split | Implemented controlled-benchmark comparison |
| Cross-module validation and ablation | Leave-one-module-out folds, OOF predictions, feature ablation and RF importance | Implemented; current labels are fault-taxonomy dominated, so graph-feature uplift is not claimed |
| Integrated ML safety evidence | OOF prediction + measured propagation + candidate mechanism matrix | Implemented research decision-support evidence |
| Candidate safety mechanisms | Rule-based recommendation CSV | Implemented candidate generation |
| Elaborated full SoC graph, GNN, confidence-calibrated ML recommendation | Not yet present | Future work |

## Graph scope note

The project now contains two complementary graph layers. The selected RTL hierarchy is automatically extracted from direct module instantiations within the 19-file OpenTitan subset and supplies topology features to the ML model. The four-node controlled safety graph is separately used to annotate and explain alert-to-safe-state fault-propagation paths. Neither graph is an elaborated full-chip netlist or a certification artefact.

## Dissertation-grade interpretation

The current experiment establishes a reproducible baseline, not a final claim that graph features improve prediction. In the present controlled campaign, the fault-code-only ablation performs the same as the full feature set for impact classification. This indicates that the observed label is strongly associated with the deliberately chosen fault taxonomy. State this result clearly: it motivates the next dissertation stage—larger multi-IP campaigns with varied fault locations, timing, severity and independent safety outcomes—where graph-aware features or a GNN can be tested fairly.
