# RTL CAD ML Dissertation Pipeline

This folder turns the dissertation into an empirical, ML-assisted RTL-analysis project. OpenTitan RTL is read only under `external/opentitan`; this folder stores the research code, plans and measured output.

## What is measured and what is planned

- `dataset/structural/`: real static features extracted from checked-out OpenTitan SystemVerilog.
- `dataset/plans/`: reproducible experiment plans only; never use these as ML labels.
- `dataset/raw/`: one JSON record per completed Verilator run.
- `dataset/processed/`: validated measured ML dataset.
- `dataset/graph/`: a typed controlled-harness safety graph and pre-run graph features.
- `dataset/propagation/`: graph paths annotated from measured alert and reset observables.
- `results/recommendations/`: explainable candidate safety mechanisms. These are research recommendations, never compliance claims.

## Mac setup

Install command-line tools with Homebrew, then restart VS Code:

```bash
brew install verilator yosys gtkwave
verilator --version
yosys -V
```

Activate Python and run the static stage now:

```bash
conda activate myproject_mtech
cd /Users/sinchanac/Documents/myproject_mtech
python rtl_cad/scripts/preflight.py
python rtl_cad/scripts/build_safety_graph.py
python rtl_cad/scripts/build_campaign_plan.py --runs-per-fault 12
```

This creates real RTL feature files and a 108-run campaign plan. It does not create fake measured data.

## Executable measurement campaign

The repository includes `benchmarks/safety_campaign_tb.sv`, a small controlled SystemVerilog research harness with timer, memory-integrity and alert-escalation paths. It is intentionally distinct from OpenTitan RTL: it validates the open-source Verilator measurement pipeline on a Mac, while OpenTitan is the real source of the static RTL architecture features.

After Homebrew installation, first run six experiments as a smoke test:

```bash
python rtl_cad/scripts/run_verilator_campaign.py --limit 6
ls rtl_cad/dataset/raw
```

Then run all 108 planned experiments:

```bash
python rtl_cad/scripts/run_verilator_campaign.py
python rtl_cad/scripts/verify_measurement_metadata.py
python rtl_cad/scripts/annotate_propagation.py
python rtl_cad/scripts/ingest_measurements.py
python rtl_cad/scripts/train_models.py
python rtl_cad/scripts/recommend_safety_mechanisms.py
python rtl_cad/scripts/visualize_results.py
python rtl_cad/scripts/summarize_experiment.py
python rtl_cad/scripts/capture_environment.py
python rtl_cad/scripts/export_midsem_evidence.py
```

The first command writes a Verilator coverage `.dat`, an LCOV `.info`, a VCD waveform and one JSON measurement record per experiment. Open a waveform after a run:

```bash
gtkwave rtl_cad/results/waves/aon_timer_001.vcd
```

`toggle_coverage` in the current benchmark dataset is an observed signal-transition count. It is not a sign-off toggle-coverage percentage. The `line_coverage` column is derived from Verilator coverage output.

The final two commands create figures under `rtl_cad/results/figures/` and a transparent experiment summary in `rtl_cad/results/experiment_summary.md`.

## Mid-semester evidence package

Run `verify_measurement_metadata.py` once for legacy completed records before rebuilding the dataset. It verifies that every Verilator JSON record has its coverage and waveform evidence, then changes a legacy `PLANNED` status to `COMPLETED`. The environment and evidence scripts create a reproducible mid-semester package under `rtl_cad/results/midsem/`. See `rtl_cad/docs/MIDSEM_EXECUTION.md` for the exact commands and annexure checklist.

## Viva-ready execution proof

From the project root, run `python rtl_cad/scripts/viva_evidence.py --experiment alert_handler_073` after the measured dataset, propagation annotations, model metrics and recommendations have been rebuilt. It prints one experiment's complete chain of evidence—fault input, measured observables, impact label, propagation path, recommendation, VCD waveform and coverage artefact—and writes a local dashboard at `rtl_cad/results/viva/viva_evidence_dashboard.html`.

For a compact reproduction from the `rtl_cad` directory, use `make viva` followed by `make midsem-check`. The latter now builds the dashboard before validating every report artefact. The dashboard is research evidence for a controlled prototype; it is not a claim of ISO 26262 certification or production automotive qualification.

## Enhancement phase: propagation and ML comparison

The project now has two analysis extensions built only from the existing completed Verilator measurements. `python rtl_cad/scripts/analyze_propagation.py` creates per-source/fault observability summaries, transition counts, and a transparent prioritisation score based on measured safe-state, reset, alert, and toggle coverage signals. `python rtl_cad/scripts/compare_ml_models.py` evaluates Dummy, linear, and Random Forest baselines on the identical module-held-out split. Run `make enhancements` from `rtl_cad/` after ingestion and baseline training; it regenerates both analyses and their figures.

Treat these as controlled-benchmark comparisons and research triage aids. They do not establish a physical full-SoC propagation path, diagnostic coverage, model generalisation, or certification performance.

## Dissertation ML validation phase

Run `python rtl_cad/scripts/evaluate_ml_protocol.py` after propagation analysis and candidate-mechanism generation. It performs leave-one-module-out validation across `aon_timer`, `sram_ctrl`, and `alert_handler`; emits 108 out-of-fold predictions; compares three classifier and three regressor baselines; runs feature ablation; derives fold-aggregated Random Forest importance; and creates a safety-evidence matrix that joins OOF predictions to measured propagation and separately rule-based candidate mechanisms.

The important conclusion is deliberately preserved in the outputs: on this controlled campaign, impact-classification accuracy is already reached with fault-code-only inputs. Therefore, topology uplift is not claimed. The defensible contribution is a reproducible methodology that reveals this limitation and defines the next data-collection stage needed to test graph-aware ML rigorously.

## Required Verilator measurement record

Each completed run must write one JSON file in `rtl_cad/dataset/raw/`. The record must be generated by the campaign adapter after the Verilator process exits successfully:

```json
{
  "experiment_id": "aon_timer_001",
  "module": "aon_timer",
  "fault_type": "threshold_offset",
  "seed": 1,
  "line_coverage": 72.5,
  "toggle_coverage": 64.1,
  "alert_seen": true,
  "reset_seen": true,
  "propagation_depth": 2,
  "simulation_time_ms": 512,
  "measurement_source": "VERILATOR"
}
```

After at least two modules have measured data:

```bash
python rtl_cad/scripts/ingest_measurements.py
python rtl_cad/scripts/train_models.py
```

`train_models.py` uses a group split by module, preventing rows from one RTL module leaking into both training and test sets. Its prediction features are only pre-simulation properties: extracted RTL structural features, fault variant, seed and controlled-harness graph descriptors. Coverage, alert, reset and propagation outcomes are not used as ML inputs.

## Dissertation claim

The feature extractor is a transparent static parser; it is not a replacement for an elaborating RTL compiler. Simulation coverage and fault outcomes are accepted only when recorded as Verilator measurements. The safety graph is an explicitly declared controlled-harness mapping, not an extracted OpenTitan SoC netlist. The ML model prioritizes verification effort, and the rule engine proposes candidate mechanisms; neither makes a safety decision nor a certification claim.
