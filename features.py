"""Feature extraction for the transparent classical-ML baseline."""

from __future__ import annotations

import networkx as nx
import pandas as pd


def make_feature_table(graph: nx.DiGraph) -> tuple[pd.DataFrame, pd.Series]:
    centrality = nx.betweenness_centrality(graph, weight="weight")
    records = []
    for node, data in graph.nodes(data=True):
        records.append(
            {
                "node": node,
                "type": data.get("type", "Unknown"),
                "asil": data.get("asil", "A"),
                "failure_mode": data.get("failure_modes", ["unknown"])[0],
                "diagnostic_coverage": float(data.get("diagnostic_coverage", 0.0)),
                "in_degree": graph.in_degree(node),
                "out_degree": graph.out_degree(node),
                "betweenness": centrality[node],
                "label": data.get("primary_mechanism", "Unknown"),
            }
        )
    frame = pd.DataFrame(records)
    y = frame.pop("label")
    frame = frame.drop(columns="node")
    return pd.get_dummies(frame, columns=["type", "asil", "failure_mode"], dtype=float), y
