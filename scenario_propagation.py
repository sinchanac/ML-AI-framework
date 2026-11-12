"""Failure-mode-aware propagation; unlike generic BFS, it follows only matching edges."""

from __future__ import annotations

import networkx as nx


def propagate_scenario(graph: nx.DiGraph, root: str, failure_mode: str) -> dict:
    if root not in graph:
        raise ValueError(f"Unknown scenario root: {root}")
    queue = [(root, failure_mode, 0)]
    visited = {(root, failure_mode)}
    events, affected_edges = [], []
    while queue:
        node, mode, depth = queue.pop(0)
        events.append({"node": node, "failure_mode": mode, "depth": depth})
        for _, target, data in graph.out_edges(node, data=True):
            if data.get("relationship") == "contains":
                continue
            if mode not in data.get("triggers", []) and "*" not in data.get("triggers", []):
                continue
            next_mode = data.get("effect_at_target", mode)
            state = (target, next_mode)
            affected_edges.append((node, target, data.get("relationship", "dependency")))
            if state not in visited:
                visited.add(state)
                queue.append((target, next_mode, depth + 1))
    return {"root": root, "initial_failure_mode": failure_mode, "events": events,
            "affected_nodes": [event["node"] for event in events], "affected_edges": affected_edges}


def evaluate_scenario(result: dict, expected_nodes: list[str], expected_terminal: str) -> dict:
    actual = set(result["affected_nodes"])
    expected = set(expected_nodes)
    true_positive = len(actual & expected)
    precision = true_positive / len(actual) if actual else 0.0
    recall = true_positive / len(expected) if expected else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"exact_node_match": actual == expected, "terminal_reached": expected_terminal in actual,
            "precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)}
