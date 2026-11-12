"""Write structured, auditable results for the dissertation experiments."""

from __future__ import annotations

import csv
import json
from pathlib import Path


def write_results(output_dir: str | Path, scenario_evaluations: list[dict], priorities) -> tuple[Path, Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    json_path = output / "scenario_results.json"
    json_path.write_text(json.dumps(scenario_evaluations, indent=2), encoding="utf-8")
    csv_path = output / "priority_queue.csv"
    priorities.to_csv(csv_path, index=False)
    return json_path, csv_path


def write_traceability_csv(output_path: str | Path, scenarios: list[dict], evaluations: list[dict]) -> Path:
    output = Path(output_path)
    with output.open("w", newline="", encoding="utf-8") as file:
        fields = ["scenario_id", "root", "failure_mode", "candidate_mechanism", "expected_terminal", "exact_node_match", "terminal_reached", "path_f1", "review_status"]
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for scenario, evaluation in zip(scenarios, evaluations):
            writer.writerow({"scenario_id": scenario["id"], "root": scenario["root"], "failure_mode": scenario["failure_mode"],
                             "candidate_mechanism": scenario["mechanism"], "expected_terminal": scenario["expected_terminal"],
                             "exact_node_match": evaluation["exact_node_match"], "terminal_reached": evaluation["terminal_reached"],
                             "path_f1": evaluation["f1"], "review_status": "requires_safety_engineer_review"})
    return output
