"""Build and validate the directed SoC dependency graph."""

from __future__ import annotations

import json
from pathlib import Path

import networkx as nx


def load_soc_graph(file_path: str | Path) -> nx.DiGraph:
    data = json.loads(Path(file_path).read_text(encoding="utf-8"))
    graph = nx.DiGraph()

    for node in data.get("nodes", []):
        if "id" not in node:
            raise ValueError("Each node needs an id.")
        graph.add_node(node["id"], **node)

    for edge in data.get("edges", []):
        source, target = edge.get("source"), edge.get("target")
        if source not in graph or target not in graph:
            raise ValueError(f"Unknown edge endpoint: {source} -> {target}")
        graph.add_edge(source, target, **edge)

    if not graph.nodes:
        raise ValueError("The input graph has no nodes.")
    return graph
