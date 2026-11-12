"""Failure propagation functions for a directed dependency graph."""

from __future__ import annotations

from collections import deque

import networkx as nx


def propagate_failure(graph: nx.DiGraph, root: str) -> dict:
    """Trace reachable downstream nodes using breadth-first traversal."""
    if root not in graph:
        raise ValueError(f"Unknown root node: {root}")

    visited = {root}
    depths = {root: 0}
    traversed_edges = []
    queue = deque([root])
    while queue:
        current = queue.popleft()
        for neighbour in graph.successors(current):
            traversed_edges.append((current, neighbour))
            if neighbour not in visited:
                visited.add(neighbour)
                depths[neighbour] = depths[current] + 1
                queue.append(neighbour)

    return {
        "root": root,
        "affected_nodes": sorted(visited, key=lambda node: (depths[node], node)),
        "depths": depths,
        "affected_edges": traversed_edges,
    }
