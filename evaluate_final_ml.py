"""Evaluate the expanded controlled dataset by holding out one RTL target."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import f1_score, mean_absolute_error
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline

try:
    from rtl_cad.scripts.train_models import FEATURES
except ModuleNotFoundError:
    from train_models import FEATURES


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); project = args.project.resolve()
    data = pd.read_csv(project / "rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv")
    if data.module.nunique() < 4: raise SystemExit("Need the three existing OpenTitan modules and at least one completed Ibex adapter before final ML evaluation.")
    missing = [feature for feature in FEATURES if feature not in data]
    if missing: raise ValueError(f"Final dataset missing model features: {missing}")
    rows, metrics = [], []
    logo = LeaveOneGroupOut()
    for fold, (train, test) in enumerate(logo.split(data, groups=data["module"]), start=1):
        train_frame, test_frame = data.iloc[train], data.iloc[test]; held_out = test_frame.module.iloc[0]
        clf = Pipeline([("impute", SimpleImputer(strategy="median")), ("model", RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced"))])
        reg = Pipeline([("impute", SimpleImputer(strategy="median")), ("model", RandomForestRegressor(n_estimators=300, random_state=42))])
        clf.fit(train_frame[FEATURES], train_frame["fault_impact_class"]); reg.fit(train_frame[FEATURES], train_frame["line_coverage"])
        classes = list(clf.named_steps["model"].classes_); probs = clf.predict_proba(test_frame[FEATURES]); preds = clf.predict(test_frame[FEATURES]); coverage = reg.predict(test_frame[FEATURES])
        high = probs[:, classes.index("high")] if "high" in classes else [0.0] * len(test_frame)
        metrics.append({"fold": fold, "held_out_module": held_out, "rows": len(test_frame), "macro_f1": f1_score(test_frame["fault_impact_class"], preds, average="macro", zero_division=0), "coverage_mae_pp": mean_absolute_error(test_frame["line_coverage"], coverage)})
        rows.extend({"experiment_id": record["experiment_id"], "module": record["module"], "design_family": record["design_family"], "fault_type": record["fault_type"], "observed_fault_impact_class": observed, "predicted_fault_impact_class": predicted, "predicted_high_probability": float(probability), "observed_line_coverage": float(record["line_coverage"]), "predicted_line_coverage": float(predicted_coverage), "fold": fold, "held_out_module": held_out} for record, observed, predicted, probability, predicted_coverage in zip(test_frame.to_dict("records"), test_frame["fault_impact_class"], preds, high, coverage))
    out = project / "rtl_cad/results/final/ml"; out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "final_oof_predictions.csv", index=False); pd.DataFrame(metrics).to_csv(out / "final_leave_one_module_out_metrics.csv", index=False)
    (out / "final_ml_metadata.json").write_text(json.dumps({"protocol": "LeaveOneGroupOut by RTL module across three existing OpenTitan targets and each measured Ibex adapter.", "scope": "Small controlled cross-design research benchmark. It does not establish full-core Ibex behaviour, broad cross-design generalisation, ISO 26262 compliance, or certification."}, indent=2) + "\n")
    print(f"Final ML evaluation complete: {len(rows)} OOF predictions across {len(metrics)} held-out modules.")


if __name__ == "__main__":
    main()
