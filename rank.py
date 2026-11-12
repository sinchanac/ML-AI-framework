"""Prioritise review tasks without claiming a formal automotive risk metric."""

from __future__ import annotations

import pandas as pd

from graph.risk_score import rank_risks


def prioritise_tasks(graph, scenario_results: dict) -> pd.DataFrame:
    risks = rank_risks(graph).set_index("node")
    impact = {node: 0 for node in graph.nodes}
    for result in scenario_results.values():
        for node in set(result["affected_nodes"]):
            impact[node] += 1
    denominator = max(impact.values()) or 1
    risks["scenario_impact"] = pd.Series(impact) / denominator
    risks["research_priority"] = 0.65 * risks["risk_score"] + 0.35 * risks["scenario_impact"]
    return risks.reset_index().sort_values("research_priority", ascending=False, ignore_index=True)
