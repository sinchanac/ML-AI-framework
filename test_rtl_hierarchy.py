import json
from pathlib import Path

import pandas as pd


PROJECT = Path(__file__).resolve().parents[1]
HIERARCHY = PROJECT / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy.json"
FEATURES = PROJECT / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy_features.csv"


def test_selected_rtl_hierarchy_has_traceable_direct_links():
    hierarchy = json.loads(HIERARCHY.read_text())
    links = {(edge["source_module"], edge["target_module"]) for edge in hierarchy["edges"]}

    assert hierarchy["graph_type"] == "directed_module_instantiation"
    assert hierarchy["node_count"] == 19
    assert hierarchy["edge_count"] >= 1
    assert ("alert_handler", "alert_handler_ping_timer") in links
    assert ("aon_timer", "aon_timer_core") in links
    assert "not_elaborated_soc_netlist" in hierarchy["scope"]


def test_hierarchy_topology_features_are_available_for_ml_merge():
    features = pd.read_csv(FEATURES)
    required = {
        "module", "hierarchy_in_degree", "hierarchy_out_degree", "hierarchy_ancestor_count",
        "hierarchy_descendant_count", "hierarchy_weak_component_size",
    }
    assert required.issubset(features.columns)
    assert int(features.loc[features["module"] == "alert_handler", "hierarchy_out_degree"].iloc[0]) >= 1
