"""Transparent, explainable research-prototype risk scoring."""

from __future__ import annotations

import networkx as nx
import pandas as pd


ASIL_WEIGHT = {"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0}


def _minmax(values: pd.Series) -> pd.Series:
    spread = values.max() - values.min()
    return pd.Series(0.0, index=values.index) if spread == 0 else (values - values.min()) / spread


def rank_risks(graph: nx.DiGraph) -> pd.DataFrame:
    centrality = nx.betweenness_centrality(graph, weight="weight")
    rows = []
    for node, attributes in graph.nodes(data=True):
        coverage_value = attributes.get("diagnostic_coverage")
        # Unknown coverage is not evidence of poor coverage. Keep it neutral in
        # the research-priority score and expose it separately for review.
        dc = float(coverage_value) if coverage_value is not None else 0.5
        rows.append(
            {
                "node": node,
                "type": attributes.get("type", "Unknown"),
                "asil": attributes.get("asil", "A"),
                "asil_weight": ASIL_WEIGHT.get(attributes.get("asil", "A"), 1.0),
                "betweenness": centrality[node],
                "diagnostic_coverage": dc,
                "coverage_status": attributes.get("coverage_source", "UNVERIFIED" if coverage_value is None else "CLAIMED_REQUIRES_REVIEW"),
                "coverage_gap": 1.0 - dc,
            }
        )
    result = pd.DataFrame(rows)
    result["asil_normalized"] = result["asil_weight"] / 4.0
    result["centrality_normalized"] = _minmax(result["betweenness"])
    result["risk_score"] = (
        0.40 * result["asil_normalized"]
        + 0.40 * result["centrality_normalized"]
        + 0.20 * result["coverage_gap"]
    )
    result = result.sort_values("risk_score", ascending=False, ignore_index=True)
    nx.set_node_attributes(graph, result.set_index("node")["risk_score"].to_dict(), "risk_score")
    return result
