PYTHON ?= python

.PHONY: preflight features hierarchy graph plan run-smoke run-all test propagation propagation-analysis seed-sensitivity ingest train compare validation enhancements recommend figures summary verify-metadata environment midsem-evidence viva midsem-check final-corpus final-graph final-plan final-priority final-figures final-analytics final-phase1 final-phase2 final-status ibex-smoke ibex-run ibex-lsu-smoke ibex-lsu-run ibex-csr-smoke ibex-csr-run ibex-ingest ibex-ml ibex-evidence priority-evaluation copilot-demo copilot

preflight:
	$(PYTHON) scripts/preflight.py

features:
	$(PYTHON) scripts/extract_rtl_features.py

plan:
	$(PYTHON) scripts/build_campaign_plan.py --runs-per-fault 12

graph:
	$(PYTHON) scripts/build_safety_graph.py

hierarchy:
	$(PYTHON) scripts/extract_rtl_hierarchy.py

run-smoke:
	$(PYTHON) scripts/run_verilator_campaign.py --limit 6

run-all:
	$(PYTHON) scripts/run_verilator_campaign.py

test:
	$(PYTHON) -m pytest -q ../tests/test_rtl_cad.py

ingest:
	$(PYTHON) scripts/ingest_measurements.py

propagation:
	$(PYTHON) scripts/annotate_propagation.py

propagation-analysis:
	$(PYTHON) scripts/analyze_propagation.py

seed-sensitivity:
	$(PYTHON) scripts/analyze_seed_sensitivity.py

train:
	$(PYTHON) scripts/train_models.py

compare:
	$(PYTHON) scripts/compare_ml_models.py

validation:
	$(PYTHON) scripts/evaluate_ml_protocol.py

enhancements: propagation-analysis seed-sensitivity compare validation figures

recommend:
	$(PYTHON) scripts/recommend_safety_mechanisms.py

figures:
	$(PYTHON) scripts/visualize_results.py

summary:
	$(PYTHON) scripts/summarize_experiment.py

verify-metadata:
	$(PYTHON) scripts/verify_measurement_metadata.py

environment:
	$(PYTHON) scripts/capture_environment.py

midsem-evidence:
	$(PYTHON) scripts/export_midsem_evidence.py

viva:
	$(PYTHON) scripts/viva_evidence.py

midsem-check: viva
	$(PYTHON) scripts/validate_midsem_evidence.py

# Final dissertation extension: all plan and prioritisation outputs preserve
# the boundary between existing measured OpenTitan evidence and planned Ibex work.
final-corpus:
	$(PYTHON) scripts/prepare_final_corpus.py

final-graph:
	$(PYTHON) scripts/build_final_safety_graph.py

final-plan:
	$(PYTHON) scripts/build_final_campaign_plan.py --runs-per-fault 12

final-priority:
	$(PYTHON) scripts/prioritize_final_safety_analysis.py

final-figures:
	$(PYTHON) scripts/visualize_final_dissertation.py

final-analytics: ibex-evidence priority-evaluation
	$(PYTHON) scripts/run_final_analytics.py

final-phase1: final-corpus final-graph final-plan

final-phase2: final-phase1 final-priority final-figures

final-status:
	$(PYTHON) scripts/prepare_final_corpus.py
	$(PYTHON) scripts/build_final_safety_graph.py
	$(PYTHON) scripts/build_final_campaign_plan.py --runs-per-fault 12
	$(PYTHON) scripts/prioritize_final_safety_analysis.py
	$(PYTHON) scripts/visualize_final_dissertation.py

# Real upstream Ibex ALU pilot: a separate, Verilator-backed branch with VCD,
# LCOV coverage, per-run JSON and a combined held-out ML evaluation.
ibex-smoke: final-phase1
	$(PYTHON) scripts/run_ibex_alu_campaign.py --limit 1

ibex-run: final-phase1
	$(PYTHON) scripts/run_ibex_alu_campaign.py

ibex-lsu-smoke: final-phase1
	$(PYTHON) scripts/run_ibex_lsu_campaign.py --limit 1

ibex-lsu-run: final-phase1
	$(PYTHON) scripts/run_ibex_lsu_campaign.py

ibex-csr-smoke: final-phase1
	$(PYTHON) scripts/run_ibex_csr_campaign.py --limit 1

ibex-csr-run: final-phase1
	$(PYTHON) scripts/run_ibex_csr_campaign.py

ibex-ingest:
	$(PYTHON) scripts/ingest_final_measurements.py

ibex-ml: ibex-ingest
	$(PYTHON) scripts/evaluate_final_ml.py

ibex-evidence: ibex-run ibex-lsu-run ibex-csr-run ibex-ml final-priority final-figures

priority-evaluation: ibex-evidence
	$(PYTHON) scripts/evaluate_prioritisation.py

# Evidence-grounded copilot. The default deterministic provider demonstrates
# the guardrail and review contract without a network model call.
copilot-demo: ibex-evidence
	$(PYTHON) scripts/safety_copilot.py --provider deterministic --limit 5

# Example local-LLM execution: make -C rtl_cad copilot PYTHON="$(which python)" COPILOT_MODEL="llama3.2"
copilot: ibex-evidence
	$(PYTHON) scripts/safety_copilot.py --provider ollama --model "$${COPILOT_MODEL:-llama3.2}" --limit 5
