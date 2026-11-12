"""Run the complete synthetic-data research prototype pipeline."""

from __future__ import annotations

import argparse
from pathlib import Path

from data.generate_synthetic import write_synthetic_data
from graph.build_graph import load_soc_graph
from graph.propagation import propagate_failure
from graph.risk_score import rank_risks
from ml.train_classical import train_baseline
from reporting.generate_report import write_report
from visualization.graph_viz import write_graph_html


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the graph-based SoC safety prototype.")
    parser.add_argument("--nodes", type=int, default=300, help="Synthetic graph node count (minimum 20).")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility.")
    parser.add_argument("--root", default=None, help="Node ID at which to initiate the failure.")
    args = parser.parse_args()

    project = Path(__file__).resolve().parent
    data_path = write_synthetic_data(project / "data" / "synthetic_soc.json", args.nodes, args.seed)
    graph = load_soc_graph(data_path)
    root = args.root or next(iter(graph.nodes))
    propagation = propagate_failure(graph, root)
    risks = rank_risks(graph)
    outputs = project / "outputs"
    metrics = train_baseline(graph, outputs, args.seed)
    graph_path = write_graph_html(graph, propagation, outputs / "soc_graph.html")
    report_path = write_report(propagation, risks, metrics, outputs / "report.html")

    print(f"Synthetic data: {data_path}")
    print(f"Graph: {graph.number_of_nodes()} nodes, {graph.number_of_edges()} edges")
    print(f"Failure root: {root}; affected nodes: {len(propagation['affected_nodes'])}")
    print("Top five risk-ranked nodes:")
    print(risks[["node", "asil", "risk_score"]].head().to_string(index=False))
    print(f"ML baseline - accuracy: {metrics['accuracy']}, macro F1: {metrics['macro_f1']}")
    print(f"Interactive graph: {graph_path}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
