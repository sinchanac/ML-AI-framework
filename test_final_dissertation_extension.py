import json
from pathlib import Path

from rtl_cad.scripts.build_final_campaign_plan import profile
from rtl_cad.scripts.build_final_safety_graph import distance
from rtl_cad.scripts.safety_copilot import SCOPE, deterministic_draft, validate
from rtl_cad.scripts.evaluate_prioritisation import metrics


PROJECT = Path(__file__).resolve().parents[1]


def test_final_scope_contains_six_targets_and_excludes_neorv32():
    scope = json.loads((PROJECT / "rtl_cad/final_dissertation/final_scope.json").read_text())
    assert len(scope["targets"]) == 6
    assert all("neorv32" not in str(target).lower() for target in scope["targets"])
    assert {target["design_family"] for target in scope["targets"]} == {"opentitan", "ibex"}


def test_seed_profile_is_deterministic_and_exposes_physical_parameters():
    assert profile(1) == profile(1)
    assert set(profile(5)) == {"injection_cycle", "fault_duration", "fault_magnitude", "bit_index"}
    assert profile(1) != profile(5)


def test_final_safety_graph_has_bottom_up_cpu_paths_to_safe_state():
    architecture = json.loads((PROJECT / "rtl_cad/final_dissertation/soc_safety_architecture.json").read_text())
    import networkx as nx
    graph = nx.DiGraph((edge["source"], edge["target"]) for edge in architecture["edges"])
    assert distance(graph, "ibex_load_store_unit", "safe_state_controller") == 3
    assert distance(graph, "sram_ctrl", "safe_state_controller") == 2


def test_final_scope_marks_only_real_adapter_targets_as_executable():
    scope = json.loads((PROJECT / "rtl_cad/final_dissertation/final_scope.json").read_text())
    state = {target["id"]: target["measurement_state"] for target in scope["targets"]}
    assert state["ibex_alu"] == "IBEX_ALU_VERILATOR_EXECUTION"
    assert state["ibex_load_store_unit"] == "IBEX_LSU_VERILATOR_EXECUTION"
    assert state["ibex_cs_registers"] == "IBEX_CSR_VERILATOR_EXECUTION"


def test_copilot_deterministic_draft_is_guardrailed_to_allowed_mechanisms():
    packet = {"target": "ibex_alu", "fault_type": "operator_corruption", "analysis_rank": 1, "priority_score": .9, "graph": {"propagation_reach": 3}, "observed": {"measured_rows": 12}, "allowed_mechanisms": [{"id": "execution_result_monitor"}, {"id": "safe_state_reaction_review"}]}
    draft = deterministic_draft(packet)
    assert draft["human_review_required"] is True
    assert draft["scope_statement"] == SCOPE
    assert validate(draft, packet) == []


def test_prioritisation_metrics_reward_an_early_high_impact_case():
    import pandas as pd
    scores = metrics(pd.DataFrame({"is_high": [True, False, False, True]}), 2)
    assert scores["precision_at_k"] == .5
    assert scores["runs_to_first_high"] == 1
