"""Compare ML baselines under one module-held-out evaluation protocol."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Share the trainer feature contract in both supported modes: direct terminal
# execution (`python rtl_cad/scripts/...`) and package import during pytest.
try:
    from rtl_cad.scripts.train_models import FEATURES
except ModuleNotFoundError:  # direct execution places scripts/ on sys.path
    from train_models import FEATURES


def classifier_models() -> dict[str, object]:
    return {
        "Dummy-most-frequent": Pipeline([("impute", SimpleImputer(strategy="median")), ("model", DummyClassifier(strategy="most_frequent"))]),
        "Logistic-regression": Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler()), ("model", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42))]),
        "Random-forest": Pipeline([("impute", SimpleImputer(strategy="median")), ("model", RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced"))]),
    }


def regressor_models() -> dict[str, object]:
    return {
        "Dummy-mean": Pipeline([("impute", SimpleImputer(strategy="median")), ("model", DummyRegressor(strategy="mean"))]),
        "Ridge": Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler()), ("model", Ridge(alpha=1.0))]),
        "Random-forest": Pipeline([("impute", SimpleImputer(strategy="median")), ("model", RandomForestRegressor(n_estimators=300, random_state=42))]),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.project.resolve()
    path = root / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    if not path.exists():
        raise SystemExit("Measured dataset not found. Run ingest_measurements.py first.")
    data = pd.read_csv(path)
    if data.module.nunique() < 2:
        raise SystemExit("Need measurements from at least two modules for group-held-out comparison.")
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=.33, random_state=42).split(data, groups=data["module"]))
    x_train, x_test = data.iloc[train][FEATURES], data.iloc[test][FEATURES]
    class_train, class_test = data.iloc[train]["fault_impact_class"], data.iloc[test]["fault_impact_class"]
    cov_train, cov_test = data.iloc[train]["line_coverage"], data.iloc[test]["line_coverage"]
    rows: list[dict[str, object]] = []
    prediction_rows: list[dict[str, object]] = []
    for name, model in classifier_models().items():
        model.fit(x_train, class_train); predicted = model.predict(x_test)
        rows.append({"task": "fault_impact_classification", "model": name, "accuracy": accuracy_score(class_test, predicted), "balanced_accuracy": balanced_accuracy_score(class_test, predicted), "macro_f1": f1_score(class_test, predicted, average="macro", zero_division=0), "mae_pp": None, "rmse_pp": None})
        prediction_rows.extend({"task": "fault_impact_classification", "model": name, "experiment_id": eid, "observed": observed, "predicted": estimate} for eid, observed, estimate in zip(data.iloc[test]["experiment_id"], class_test, predicted))
    for name, model in regressor_models().items():
        model.fit(x_train, cov_train); predicted = model.predict(x_test)
        rows.append({"task": "coverage_regression", "model": name, "accuracy": None, "balanced_accuracy": None, "macro_f1": None, "mae_pp": mean_absolute_error(cov_test, predicted), "rmse_pp": mean_squared_error(cov_test, predicted) ** 0.5})
        prediction_rows.extend({"task": "coverage_regression", "model": name, "experiment_id": eid, "observed": float(observed), "predicted": float(estimate)} for eid, observed, estimate in zip(data.iloc[test]["experiment_id"], cov_test, predicted))
    comparison = pd.DataFrame(rows)
    out = root / "rtl_cad/results/ml_comparison"; out.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(out / "model_comparison.csv", index=False)
    pd.DataFrame(prediction_rows).to_csv(out / "comparison_held_out_predictions.csv", index=False)
    metadata = {
        "protocol": "Single GroupShuffleSplit by RTL module; all models use the exact same split.",
        "held_out_modules": sorted(data.iloc[test].module.unique()), "training_modules": sorted(data.iloc[train].module.unique()),
        "feature_count": len(FEATURES),
        "feature_scope": "Only fault variant and seed-derived physical profile parameters, static RTL, controlled safety-graph, and selected-corpus hierarchy features. Seed identifiers, coverage, alert, reset, propagation and runtime outcomes are excluded.",
        "caution": "Small controlled benchmark. Scores compare baselines under this split only; they are not claims of generalisation to production automotive SoCs, ISO 26262 compliance, or certification performance.",
    }
    (out / "comparison_metadata.json").write_text(json.dumps(metadata, indent=2))
    print(f"ML comparison complete. Held-out modules: {metadata['held_out_modules']}; {len(comparison)} model/task results.")


if __name__ == "__main__":
    main()
