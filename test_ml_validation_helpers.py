import pandas as pd

from rtl_cad.scripts.evaluate_ml_protocol import score_classification


def test_classification_scoring_reports_perfect_predictions():
    observed = pd.Series(["high", "low", "high", "low"])
    result = score_classification(observed, ["high", "low", "high", "low"])
    assert result == {"accuracy": 1.0, "balanced_accuracy": 1.0, "macro_f1": 1.0}
