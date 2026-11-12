"""Views that keep unit, subsystem, and SoC analysis traceable."""

from __future__ import annotations

import networkx as nx


def level_view(graph: nx.DiGraph, level: str) -> nx.DiGraph:
    selected = [node for node, data in graph.nodes(data=True) if data.get("level") == level]
    return graph.subgraph(selected).copy()


def parent_of(graph: nx.DiGraph, node: str) -> str:
    return graph.nodes[node].get("parent") or node


def subsystem_view(graph: nx.DiGraph) -> nx.DiGraph:
    result = nx.DiGraph()
    for node, data in graph.nodes(data=True):
        if data.get("level") == "subsystem":
            result.add_node(node, **data)
    for source, target, data in graph.edges(data=True):
        if data.get("relationship") == "contains":
            continue
        source_parent, target_parent = parent_of(graph, source), parent_of(graph, target)
        if source_parent != target_parent and source_parent in result and target_parent in result:
            result.add_edge(source_parent, target_parent, relationship=data.get("relationship"))
    return result
