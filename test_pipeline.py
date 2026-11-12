from pathlib import Path

from data.generate_synthetic import generate_soc_data, write_synthetic_data
from graph.build_graph import load_soc_graph
from graph.propagation import propagate_failure
from graph.risk_score import rank_risks
from ml.features import make_feature_table


def test_generated_graph_loads_and_propagates(tmp_path: Path):
    path = write_synthetic_data(tmp_path / "soc.json", node_count=48, seed=7)
    graph = load_soc_graph(path)
    result = propagate_failure(graph, next(iter(graph.nodes)))
    assert graph.number_of_nodes() == 48
    assert result["affected_nodes"][0] == next(iter(graph.nodes))


def test_risk_scores_are_bounded(tmp_path: Path):
    path = write_synthetic_data(tmp_path / "soc.json", node_count=48, seed=8)
    risks = rank_risks(load_soc_graph(path))
    assert risks["risk_score"].between(0, 1).all()
    assert risks["risk_score"].is_monotonic_decreasing


def test_feature_table_has_synthetic_labels(tmp_path: Path):
    path = write_synthetic_data(tmp_path / "soc.json", node_count=48, seed=9)
    features, labels = make_feature_table(load_soc_graph(path))
    assert len(features) == 48
    assert len(labels.unique()) >= 4


def test_generator_marks_data_as_synthetic():
    assert generate_soc_data(24, 42)["metadata"]["synthetic"] is True
