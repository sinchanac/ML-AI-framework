"""Build bottom-up propagation features from the declared final safety graph."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import networkx as nx
import pandas as pd


def distance(graph: nx.DiGraph, source: str, target: str) -> int:
    try:
        return int(nx.shortest_path_length(graph, source, target))
    except nx.NetworkXNoPath:
        return -1


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); project = args.project.resolve()
    architecture = json.loads((project / "rtl_cad/final_dissertation/soc_safety_architecture.json").read_text())
    graph = nx.DiGraph()
    graph.add_nodes_from((node["id"], node) for node in architecture["nodes"])
    graph.add_edges_from((edge["source"], edge["target"], edge) for edge in architecture["edges"])
    centrality = nx.betweenness_centrality(graph, normalized=True)
    rows = []
    for node, attrs in graph.nodes(data=True):
        if attrs.get("kind") != "rtl_target":
            continue
        descendants = nx.descendants(graph, node)
        rows.append({
            "target": node, "graph_in_degree": graph.in_degree(node), "graph_out_degree": graph.out_degree(node),
            "graph_betweenness": round(centrality[node], 6), "graph_propagation_reach": len(descendants),
            "graph_safe_state_distance": distance(graph, node, "safe_state_controller"),
            "graph_reaches_safe_state": int("safe_state_controller" in descendants),
            "graph_scope": architecture["scope"],
        })
    out = project / "rtl_cad/dataset/final/graph"; out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "final_safety_graph_features.csv", index=False)
    pd.DataFrame(architecture["edges"]).to_csv(out / "final_safety_graph_edges.csv", index=False)
    (out / "final_safety_graph.json").write_text(json.dumps({"scope": architecture["scope"], "nodes": architecture["nodes"], "edges": architecture["edges"]}, indent=2) + "\n")
    print(f"Built final safety graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} propagation edges.")


if __name__ == "__main__":
    main()
