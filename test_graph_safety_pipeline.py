import json
from pathlib import Path

from rtl_cad.scripts.annotate_propagation import path_for
from rtl_cad.scripts.build_safety_graph import shortest_distance

PROJECT = Path(__file__).resolve().parents[1]


def test_controlled_safety_graph_has_safe_state_paths():
    graph = json.loads((PROJECT / "rtl_cad/safety_architecture.json").read_text())
    adjacency = {}
    for edge in graph["edges"]:
        adjacency.setdefault(edge["source"], []).append(edge["target"])
    assert shortest_distance(adjacency, "aon_timer", "safe_state_controller") == 2
    assert shortest_distance(adjacency, "sram_ctrl", "safe_state_controller") == 2


def test_propagation_annotation_uses_controlled_safe_state_endpoint():
    path = path_for({"module": "aon_timer", "alert_seen": True, "reset_seen": True})
    assert path == ["aon_timer", "alert_handler", "safe_state_controller"]
