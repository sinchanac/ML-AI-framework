"""Run a dissertation-grade, cross-module evaluation of the ML prototype.

Every outer fold holds out one RTL target module.  Thus no experiments from a
held-out IP can appear in its training set.  The resulting out-of-fold (OOF)
predictions are then joined with independently measured propagation evidence;
they are not used as training features or safety labels.
"""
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
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

try:
    from rtl_cad.scripts.train_models import FEATURES
except ModuleNotFoundError:
    from train_models import FEATURES


def classifier(kind: str) -> Pipeline:
    models = {
        "Dummy-most-frequent": DummyClassifier(strategy="most_frequent"),
        "Logistic-regression": LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42),
        "Random-forest": RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced"),
    }
    steps = [("impute", SimpleImputer(strategy="median"))]
    if kind == "Logistic-regression": steps.append(("scale", StandardScaler()))
    steps.append(("model", models[kind]))
    return Pipeline(steps)


def regressor(kind: str) -> Pipeline:
    models = {
        "Dummy-mean": DummyRegressor(strategy="mean"),
        "Ridge": Ridge(alpha=1.0),
        "Random-forest": RandomForestRegressor(n_estimators=300, random_state=42),
    }
    steps = [("impute", SimpleImputer(strategy="median"))]
    if kind == "Ridge": steps.append(("scale", StandardScaler()))
    steps.append(("model", models[kind]))
    return Pipeline(steps)


def score_classification(observed: pd.Series, predicted: object) -> dict[str, float]:
    return {
        "accuracy": accuracy_score(observed, predicted),
        "balanced_accuracy": balanced_accuracy_score(observed, predicted),
        "macro_f1": f1_score(observed, predicted, average="macro", zero_division=0),
    }


def make_safety_evidence(root: Path, oof: pd.DataFrame) -> None:
    propagation = pd.read_csv(root / "rtl_cad/dataset/propagation/measured_propagation_events.csv")
    priority = pd.read_csv(root / "rtl_cad/results/propagation/propagation_observability_summary.csv")
    recommendations = pd.read_csv(root / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv")
    merged = oof.merge(propagation[["experiment_id", "source_node", "reaches_safe_state"]], on="experiment_id", validate="one_to_one")
    merged["observed_high"] = (merged["observed_fault_impact_class"] == "high").astype(float)
    merged["predicted_high"] = (merged["predicted_fault_impact_class"] == "high").astype(float)
    evidence = merged.groupby(["source_node", "fault_type"], as_index=False).agg(
        experiments=("experiment_id", "size"),
        observed_high_rate=("observed_high", "mean"),
        oof_predicted_high_rate=("predicted_high", "mean"),
        mean_high_probability=("predicted_high_probability", "mean"),
        mean_prediction_confidence=("prediction_confidence", "mean"),
        safe_state_observed_rate=("reaches_safe_state", "mean"),
    )
    evidence = evidence.merge(priority[["source_node", "fault_type", "propagation_observability_priority"]], on=["source_node", "fault_type"], validate="one_to_one")
    candidates = recommendations.groupby(["module", "fault_type"])["mechanism_id"].agg(lambda values: "; ".join(sorted(set(values)))).reset_index()
    evidence = evidence.merge(candidates, left_on=["source_node", "fault_type"], right_on=["module", "fault_type"], how="left").drop(columns="module")
    evidence["safety_evidence_scope"] = "OOF ML prediction plus measured controlled-harness propagation; candidate mechanism only"
    out = root / "rtl_cad/results/safety_case"; out.mkdir(parents=True, exist_ok=True)
    evidence.sort_values(["propagation_observability_priority", "source_node"], ascending=[False, True]).to_csv(out / "safety_analysis_evidence_matrix.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); root = args.project.resolve()
    data_path = root / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    required = [data_path, root / "rtl_cad/dataset/propagation/measured_propagation_events.csv", root / "rtl_cad/results/propagation/propagation_observability_summary.csv", root / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv"]
    missing = [str(path.relative_to(root)) for path in required if not path.exists()]
    if missing: raise SystemExit("Missing evaluation inputs: " + ", ".join(missing))
    data = pd.read_csv(data_path)
    groups = data["module"]
    if groups.nunique() < 3: raise SystemExit("Leave-one-module-out evaluation requires at least three modules.")
    logo = LeaveOneGroupOut()
    metric_rows: list[dict[str, object]] = []
    ablation_rows: list[dict[str, object]] = []
    oof_rows: list[dict[str, object]] = []
    importance_rows: list[dict[str, object]] = []
    static = [feature for feature in FEATURES if feature.startswith("rtl_")]
    profile = ["fault_variant", "injection_cycle", "fault_duration", "fault_magnitude", "bit_index"]
    feature_sets = {"fault-profile-only": profile, "fault-profile-plus-static-RTL": [*profile, *static], "full-profile-plus-topology": FEATURES}
    for fold, (train, test) in enumerate(logo.split(data, groups=groups), start=1):
        train_data, test_data = data.iloc[train], data.iloc[test]
        held_out = test_data["module"].iloc[0]
        for name in ["Dummy-most-frequent", "Logistic-regression", "Random-forest"]:
            model = classifier(name); model.fit(train_data[FEATURES], train_data["fault_impact_class"]); pred = model.predict(test_data[FEATURES])
            metric_rows.append({"task": "fault_impact_classification", "model": name, "fold": fold, "held_out_module": held_out, **score_classification(test_data["fault_impact_class"], pred), "mae_pp": None, "rmse_pp": None})
        for name in ["Dummy-mean", "Ridge", "Random-forest"]:
            model = regressor(name); model.fit(train_data[FEATURES], train_data["line_coverage"]); pred = model.predict(test_data[FEATURES])
            metric_rows.append({"task": "coverage_regression", "model": name, "fold": fold, "held_out_module": held_out, "accuracy": None, "balanced_accuracy": None, "macro_f1": None, "mae_pp": mean_absolute_error(test_data["line_coverage"], pred), "rmse_pp": mean_squared_error(test_data["line_coverage"], pred) ** .5})
        for feature_name, feature_list in feature_sets.items():
            clf = classifier("Random-forest"); clf.fit(train_data[feature_list], train_data["fault_impact_class"]); class_pred = clf.predict(test_data[feature_list])
            ablation_rows.append({"task": "fault_impact_classification", "feature_set": feature_name, "fold": fold, "held_out_module": held_out, **score_classification(test_data["fault_impact_class"], class_pred), "mae_pp": None})
            reg = regressor("Random-forest"); reg.fit(train_data[feature_list], train_data["line_coverage"]); coverage_pred = reg.predict(test_data[feature_list])
            ablation_rows.append({"task": "coverage_regression", "feature_set": feature_name, "fold": fold, "held_out_module": held_out, "accuracy": None, "balanced_accuracy": None, "macro_f1": None, "mae_pp": mean_absolute_error(test_data["line_coverage"], coverage_pred)})
        # Preserve OOF outputs only from the declared full-feature RF baseline.
        clf = classifier("Random-forest"); clf.fit(train_data[FEATURES], train_data["fault_impact_class"])
        class_pred = clf.predict(test_data[FEATURES]); probabilities = clf.predict_proba(test_data[FEATURES]); classes = list(clf.named_steps["model"].classes_)
        high_probability = probabilities[:, classes.index("high")] if "high" in classes else [0.0] * len(test_data)
        confidence = probabilities.max(axis=1)
        reg = regressor("Random-forest"); reg.fit(train_data[FEATURES], train_data["line_coverage"]); coverage_pred = reg.predict(test_data[FEATURES])
        for row, predicted_class, high_prob, conf, predicted_cov in zip(test_data.to_dict("records"), class_pred, high_probability, confidence, coverage_pred):
            oof_rows.append({"experiment_id": row["experiment_id"], "module": row["module"], "fault_type": row["fault_type"], "observed_fault_impact_class": row["fault_impact_class"], "predicted_fault_impact_class": predicted_class, "predicted_high_probability": float(high_prob), "prediction_confidence": float(conf), "observed_line_coverage": row["line_coverage"], "predicted_line_coverage": float(predicted_cov), "fold": fold, "held_out_module": held_out})
        importances = clf.named_steps["model"].feature_importances_
        importance_rows.extend({"fold": fold, "held_out_module": held_out, "feature": feature, "importance": float(importance)} for feature, importance in zip(FEATURES, importances))
    out = root / "rtl_cad/results/ml_validation"; out.mkdir(parents=True, exist_ok=True)
    metrics = pd.DataFrame(metric_rows); ablation = pd.DataFrame(ablation_rows); oof = pd.DataFrame(oof_rows); importance = pd.DataFrame(importance_rows)
    metrics.to_csv(out / "leave_one_module_out_metrics.csv", index=False)
    ablation.to_csv(out / "feature_ablation_metrics.csv", index=False)
    oof.to_csv(out / "oof_predictions.csv", index=False)
    importance.groupby("feature", as_index=False).agg(mean_importance=("importance", "mean"), fold_std=("importance", "std")).sort_values("mean_importance", ascending=False).to_csv(out / "rf_feature_importance.csv", index=False)
    metadata = {"protocol": "LeaveOneGroupOut by RTL module. Each module is held out once; no same-module measurements are used for its training.", "folds": int(groups.nunique()), "held_out_modules": sorted(groups.unique().tolist()), "full_feature_count": len(FEATURES), "feature_sets": {key: len(value) for key, value in feature_sets.items()}, "leakage_control": "Coverage, alert, reset, propagation, runtime, impact label and recommendation fields are excluded from model inputs.", "scope": "Small controlled benchmark. Results quantify reproducibility and comparative behaviour, not production generalisation, ISO 26262 compliance, diagnostic coverage, or certification."}
    (out / "validation_metadata.json").write_text(json.dumps(metadata, indent=2))
    make_safety_evidence(root, oof)
    print(f"Leave-one-module-out ML validation complete: {len(metrics)} fold/model task records, {len(oof)} OOF predictions.")


if __name__ == "__main__":
    main()
