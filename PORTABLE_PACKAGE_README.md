# RTL CAD ML Dissertation — Portable Execution Package

## Purpose

This package is a self-contained evidence bundle for the M.Tech dissertation prototype: **An Integrated AI and Machine Learning Framework for Graph-Based Safety Analysis, Failure Propagation, and Safety Mechanism Recommendation in ISO 26262-Compliant Automotive SoCs**.

It contains the complete project-authored Python and SystemVerilog source, the test suite, measured campaign outputs, figures, VCD waveforms, reports, trained-model artefacts, and the browser-ready viva evidence pack. It is intended for review, demonstration, and reproducible execution on another macOS system.

## What is included

- `rtl_cad/scripts/` — the executable pipeline stages.
- `rtl_cad/benchmarks/safety_campaign_tb.sv` — controlled SystemVerilog fault-injection harness.
- `rtl_cad/dataset/` — structural RTL features, campaign plans, 108 measured JSON records, processed ML data, graph data, hierarchy data, and propagation annotations.
- `rtl_cad/results/` — coverage evidence, 108 VCD waveforms, figures, ML metrics, model artefacts, recommendations, and viva dashboard.
- `rtl_cad/docs/` — execution reports and supporting documentation.
- `tests/` — automated tests.
- `requirements.txt` and `pyproject.toml` — Python dependency and test configuration.
- `OPENTITAN_SOURCE_PROVENANCE.md` — the exact external-source revision and retrieval command.

## Deliberately excluded items

The package excludes Python caches, Verilator build products, operating-system metadata, and the 314 MB external OpenTitan clone. These are either rebuildable or publicly retrievable. The exact OpenTitan revision is pinned in `OPENTITAN_SOURCE_PROVENANCE.md`; clone it before re-running static RTL extraction.

## Requirements on the receiving Mac

1. Apple Silicon macOS with a terminal.
2. Miniconda or Conda with Python 3.12.
3. Homebrew and Verilator:

```bash
brew install verilator
verilator --version
```

4. Python packages:

```bash
conda create -n myproject_mtech python=3.12 -y
conda activate myproject_mtech
pip install -r requirements.txt
```

`gtkwave` and `yosys` are optional for waveform viewing and supplementary RTL exploration:

```bash
brew install gtkwave yosys
```

## Open the existing evidence immediately

After extracting the ZIP, open the portable dashboard; it embeds its graph images and does not depend on the original machine path:

```bash
cd RTL_CAD_ML_Portable_Execution_Package
open -a Safari rtl_cad/results/viva/viva_evidence_pack_self_contained.html
```

For an individual selected experiment:

```bash
python rtl_cad/scripts/viva_evidence.py --experiment alert_handler_077
```

The VCD traces are under `rtl_cad/results/waves/`. When GTKWave is installed:

```bash
gtkwave rtl_cad/results/waves/alert_handler_077.vcd
```

## Reproduce the measured pipeline

From the extracted-package root:

```bash
conda activate myproject_mtech
python rtl_cad/scripts/preflight.py
python rtl_cad/scripts/build_safety_graph.py
python rtl_cad/scripts/build_campaign_plan.py --runs-per-fault 12
python rtl_cad/scripts/run_verilator_campaign.py --force
python rtl_cad/scripts/annotate_propagation.py
python rtl_cad/scripts/ingest_measurements.py
python rtl_cad/scripts/analyze_seed_sensitivity.py
python rtl_cad/scripts/analyze_propagation.py
python rtl_cad/scripts/recommend_safety_mechanisms.py
python rtl_cad/scripts/train_models.py
python rtl_cad/scripts/compare_ml_models.py
python rtl_cad/scripts/evaluate_ml_protocol.py
python rtl_cad/scripts/visualize_results.py
python rtl_cad/scripts/viva_evidence.py --experiment alert_handler_077
python rtl_cad/scripts/validate_midsem_evidence.py
pytest -q
```

The full campaign is 108 deterministic simulations: 3 selected RTL targets × 3 fault variants × 12 reproducibility seeds. A seed produces a deterministic physical profile — injection time, duration, magnitude, and bit location — while the seed identifier itself is not used as an ML feature.

## Evidence scope

This is a controlled research prototype. OpenTitan is used as an open-source RTL reference corpus; the safety graph is a declared controlled-harness abstraction. The results support reproducibility, traceability, graph-assisted safety-analysis workflow evaluation, and ML-methodology analysis. They do **not** establish ISO 26262 certification, full-SoC verification, diagnostic coverage, or production automotive qualification.
