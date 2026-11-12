import json
from pathlib import Path

from ai_prioritize.rank import prioritise_tasks
from graph.build_graph import load_soc_graph
from graph.hierarchy import subsystem_view
from graph.scenario_propagation import evaluate_scenario, propagate_scenario


PROJECT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT / "data" / "dissertation_soc.json"


def test_all_hand_authored_scenarios_match_expected_paths():
    data = json.loads(DATA_PATH.read_text())
    graph = load_soc_graph(DATA_PATH)
    for scenario in data["scenarios"]:
        result = propagate_scenario(graph, scenario["root"], scenario["failure_mode"])
        evaluation = evaluate_scenario(result, scenario["expected_nodes"], scenario["expected_terminal"])
        assert evaluation["exact_node_match"]
        assert evaluation["terminal_reached"]


def test_subsystem_view_is_smaller_than_full_graph():
    graph = load_soc_graph(DATA_PATH)
    assert 1 < len(subsystem_view(graph)) < len(graph)


def test_priority_includes_every_graph_node():
    data = json.loads(DATA_PATH.read_text())
    graph = load_soc_graph(DATA_PATH)
    results = {s["id"]: propagate_scenario(graph, s["root"], s["failure_mode"]) for s in data["scenarios"]}
    priorities = prioritise_tasks(graph, results)
    assert len(priorities) == len(graph)
