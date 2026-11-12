"""Interactive PyVis visualisation for the graph and selected propagation path."""

from __future__ import annotations

from pathlib import Path

import networkx as nx
from pyvis.network import Network


ASIL_COLOURS = {"A": "#55a868", "B": "#f0ad4e", "C": "#e67e22", "D": "#d9534f"}


def write_graph_html(graph: nx.DiGraph, propagation: dict, output_path: str | Path) -> Path:
    highlighted = {(edge[0], edge[1]) for edge in propagation["affected_edges"]}
    net = Network(height="760px", width="100%", directed=True, bgcolor="#ffffff", font_color="#202124")
    for node, data in graph.nodes(data=True):
        risk = float(data.get("risk_score", 0.0))
        title = (
            f"<b>{node}</b><br>Type: {data.get('type')}<br>ASIL: {data.get('asil')}"
            f"<br>Risk score: {risk:.3f}<br>DC: {data.get('diagnostic_coverage')}"
            f"<br>Coverage source: {data.get('coverage_source', 'UNVERIFIED')}"
        )
        net.add_node(node, label=node, title=title, color=ASIL_COLOURS.get(data.get("asil"), "#999999"), size=14 + 34 * risk)
    for source, target, data in graph.edges(data=True):
        is_affected = (source, target) in highlighted
        net.add_edge(source, target, color="#c62828" if is_affected else "#9e9e9e", width=3 if is_affected else 1, title=data.get("type", "dependency"))
    net.set_options('{"physics":{"stabilization":{"iterations":150}},"edges":{"arrows":{"to":{"enabled":true}}}}')
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    net.write_html(str(output), open_browser=False)
    return output
