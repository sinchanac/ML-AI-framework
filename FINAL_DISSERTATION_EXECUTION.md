# Cross-Design Graph-Aware RTL Safety Analysis: Execution Guide

## Purpose and scope

This project is a single, controlled, multi-target research workflow for
AI-assisted safety analysis of open-source RTL. It uses six safety-relevant
targets from OpenTitan and Ibex to demonstrate the path from local fault
injection to a controlled safety response:

`RTL target → detection monitor → alert aggregation → controlled safe state`

The work is ISO 26262-aligned in vocabulary and analysis intent; it is not an
ISO 26262 certification, diagnostic-coverage claim, or production automotive
SoC qualification.

## Controlled corpus and campaign design

The reproducible corpus contains 216 candidate experiments, each defined by a
fault type and twelve deterministic physical profiles (seed-derived injection
cycle, duration, magnitude and bit location).

| Corpus portion | Targets | Candidate experiments | Evidence status |
| --- | --- | ---: | --- |
| Safety IP | AON timer, SRAM controller, alert handler | 108 | Completed Verilator evidence |
| CPU execution/data path | Ibex ALU, Ibex load-store unit | 72 | Completed Verilator evidence |
| CPU control path | Ibex CSR / exception control | 36 | Completed Verilator evidence |

The completed dataset contains 216 measured records. All six targets follow
the same evidence contract: JSON measurement, VCD waveform and LCOV coverage.

Create the static corpus, declared safety graph and reproducible campaign:

```bash
conda activate myproject_mtech
cd /Users/sinchanac/Documents/myproject_mtech
make -C rtl_cad PYTHON="$(which python)" final-phase1
```

## RTL simulation and safety observability

The controlled harnesses instantiate version-pinned upstream RTL without
modifying its source. Their boundary-level fault scenarios are:

- OpenTitan safety IP: timer, SRAM-integrity and alert-escalation faults.
- Ibex ALU: operand bit flip, operator corruption and result bit flip.
- Ibex LSU: load-data corruption, bus-error masking and delayed request grant.
- Ibex CSR: control-state corruption, exception masking and interrupt delay.

Each completed execution writes a fault-parameter record, waveform, coverage
artefacts and monitor observations. The monitor converts observed mismatch,
masked error indication or sustained request delay into the declared alert and
safe-state observables. It is a research safety-monitor policy, not a claim
about production Ibex safety logic.

Run or reproduce all completed evidence:

```bash
make -C rtl_cad PYTHON="$(which python)" ibex-evidence
python -m pytest -q
```

Evidence outputs:

- `rtl_cad/dataset/final/raw/final_*.json` — one provenance record per run.
- `rtl_cad/results/final/waves/*.vcd` — signal-level execution evidence.
- `rtl_cad/results/final/coverage/*.info` — LCOV line coverage.
- `rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv` — 216 measured rows only.

## Graph and machine-learning analysis

The controlled safety graph expresses the bottom-up architectural hypothesis:
fault-source nodes feed a detection boundary, then alert aggregation, then a
controlled-safe-state endpoint. It is deliberately declared rather than
presented as an extracted full-SoC netlist.

Static RTL features, graph connectivity, propagation reach, complexity and
out-of-fold Random Forest risk estimates feed an explainable analysis queue.
The ML protocol holds out one RTL module at a time and reports macro-F1 and
coverage MAE. These metrics indicate behaviour on this small controlled corpus
only; they are not claims of generalisation to arbitrary SoCs.

The prioritisation layer combines:

`0.25 criticality + 0.20 connectivity + 0.20 propagation + 0.15 complexity + 0.20 OOF ML risk`

All 18 fault groups have held-out ML-risk evidence after the six-module
campaign. The CSR path covers control-state corruption, exception masking and
interrupt-acknowledgement delay at the CSR harness boundary.

## Prioritisation evaluation

The project compares combined graph-plus-ML, ML-only, structural graph-only
and 200 deterministic random orderings using Precision@K, Recall@K and
NDCG@K against observed completed-campaign labels:

```bash
make -C rtl_cad PYTHON="$(which python)" priority-evaluation
```

The current corpus is fault-focused and therefore contains many high-impact
outcomes. Random precision is consequently already high. This evaluation is a
calibration result, not an inflated claim: ML-only ranking is stronger than
random at K=50 in this corpus, while the combined score requires calibration.
A balanced future campaign should add no-effect/low-impact controls and an
independent design family.

## Human-reviewed LLM safety copilot

The project also provides a bounded LLM copilot layer. It does not replace the
Random Forest risk model or execute RTL. It receives a structured evidence
packet containing the queue rank, graph features, measured fault observations,
held-out ML probability and an approved safety-mechanism taxonomy. It can
produce a traceable explanation, candidate mechanism IDs and the next review
action. A guardrail rejects any mechanism outside the taxonomy and requires a
human-review flag in every accepted output.

Run the offline, deterministic demonstration of the same evidence and
guardrail contract:

```bash
make -C rtl_cad PYTHON="$(which python)" copilot-demo
```

For a local LLM after installing and starting Ollama, use:

```bash
make -C rtl_cad PYTHON="$(which python)" copilot COPILOT_MODEL="llama3.2"
```

An optional OpenAI provider is available through the Python Responses API when
the `openai` package, an `OPENAI_API_KEY`, and a selected API model are
available. Keep keys outside source control. The official OpenAI Python
library documents Responses API usage and environment-variable API-key
configuration: [OpenAI Python API reference](https://developers.openai.com/api/reference/python).

Outputs are written to `rtl_cad/results/final/llm/`; they are recommendation
drafts for review, never certification or autonomous safety decisions.

## Viewing evidence

```bash
open rtl_cad/results/final/figures/bottom_up_safety_architecture.png
open rtl_cad/results/final/figures/ai_safety_analysis_priority_queue.png
open rtl_cad/results/final/figures/cross_design_campaign_composition.png
open rtl_cad/results/final/figures/prioritisation_evaluation.png
```

## Continuing the research workflow

The next research-scale evaluation is an independent design family with a
balanced no-effect/low-impact control set. It should compare static-feature
Random Forest, graph-feature Random Forest and a GNN using design-family
holdout plus Precision@K/Recall@K/NDCG@K for prioritisation.
