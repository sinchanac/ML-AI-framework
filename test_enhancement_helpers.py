import pandas as pd

from rtl_cad.scripts.analyze_propagation import risk_index
from rtl_cad.scripts.compare_ml_models import classifier_models, regressor_models


def test_propagation_priority_prefers_safe_state_observable_group():
    frame = pd.DataFrame({
        "safe_state_rate": [1.0, 0.0], "reset_rate": [1.0, 0.0],
        "alert_rate": [1.0, 0.0], "mean_toggle_coverage": [32.0, 32.0],
    })
    scores = risk_index(frame)
    assert scores.iloc[0] == 100.0
    assert scores.iloc[1] == 10.0


def test_comparison_contains_transparent_baselines_and_random_forest():
    assert set(classifier_models()) == {"Dummy-most-frequent", "Logistic-regression", "Random-forest"}
    assert set(regressor_models()) == {"Dummy-mean", "Ridge", "Random-forest"}
