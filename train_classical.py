"""Random Forest baseline and evaluation for synthetic candidate labels."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import train_test_split

from ml.features import make_feature_table


def train_baseline(graph, output_dir: str | Path, seed: int = 42) -> dict:
    features, labels = make_feature_table(graph)
    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.25, random_state=seed, stratify=labels
    )
    model = RandomForestClassifier(n_estimators=300, random_state=seed, class_weight="balanced")
    model.fit(x_train, y_train)
    predicted = model.predict(x_test)
    probabilities = model.predict_proba(x_test)
    classes = model.classes_
    top_k = min(3, len(classes))
    top_k_predictions = classes[probabilities.argsort(axis=1)[:, -top_k:]]
    top_k_accuracy = sum(label in choices for label, choices in zip(y_test, top_k_predictions)) / len(y_test)

    result = {
        "accuracy": round(float(accuracy_score(y_test, predicted)), 4),
        "macro_f1": round(float(f1_score(y_test, predicted, average="macro", zero_division=0)), 4),
        "top_3_accuracy": round(float(top_k_accuracy), 4),
        "classification_report": classification_report(y_test, predicted, output_dict=True, zero_division=0),
        "note": "Metrics use synthetic, rule-based labels and are not safety-validation evidence.",
    }
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "feature_columns": list(features.columns)}, output / "random_forest.joblib")
    (output / "ml_metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
