"""Run all graph, scenario, hierarchy, and traceability experiments."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from ai_prioritize.rank import prioritise_tasks
from graph.build_graph import load_soc_graph
from graph.hierarchy import level_view, subsystem_view
from graph.scenario_propagation import evaluate_scenario, propagate_scenario
from reporting.dissertation_report import write_results, write_traceability_csv
from visualization.graph_viz import write_graph_html


def main() -> None:
    parser = argparse.ArgumentParser(description="Run dissertation-grade graph safety experiments.")
    parser.add_argument("--input", default="data/dissertation_soc.json")
    parser.add_argument("--output", default="outputs/dissertation")
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    graph = load_soc_graph(args.input)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    results, evaluations = {}, []
    for scenario in data["scenarios"]:
        result = propagate_scenario(graph, scenario["root"], scenario["failure_mode"])
        evaluation = evaluate_scenario(result, scenario["expected_nodes"], scenario["expected_terminal"])
        result["evaluation"] = evaluation
        results[scenario["id"]] = result
        evaluations.append(evaluation)
        write_graph_html(graph, {"affected_edges": [(u, v) for u, v, _ in result["affected_edges"]]}, output / f"{scenario['id'].lower()}.html")
    priorities = prioritise_tasks(graph, results)
    write_results(output, [{"scenario_id": scenario["id"], **results[scenario["id"]]} for scenario in data["scenarios"]], priorities)
    write_traceability_csv(output / "traceability_matrix.csv", data["scenarios"], evaluations)
    (output / "unit_nodes.json").write_text(json.dumps(list(level_view(graph, "unit").nodes), indent=2), encoding="utf-8")
    (output / "subsystem_nodes.json").write_text(json.dumps(list(subsystem_view(graph).nodes), indent=2), encoding="utf-8")
    print(f"Executed {len(results)} scenarios. Outputs: {output}")
    for scenario_id, result in results.items():
        print(f"{scenario_id}: F1={result['evaluation']['f1']}, affected={result['affected_nodes']}")


if __name__ == "__main__":
    main()
