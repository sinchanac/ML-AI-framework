"""Train an explainable baseline without leakage across RTL modules."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import joblib, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import classification_report, mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# These are available before the simulation run. Do not add coverage, alert,
# reset, propagation or runtime results here: they are labels/outcomes.
FEATURES=["fault_variant","injection_cycle","fault_duration","fault_magnitude","bit_index","rtl_source_lines","rtl_port_tokens","rtl_always_ff_blocks","rtl_always_comb_blocks","rtl_assignments","rtl_if_statements","rtl_case_statements","rtl_instance_candidates","graph_in_degree","graph_out_degree","graph_safe_state_distance","graph_reaches_safe_state","graph_rtl_source_lines","graph_rtl_always_ff_blocks","graph_rtl_if_statements","graph_rtl_case_statements","graph_rtl_instance_candidates","hierarchy_in_degree","hierarchy_out_degree","hierarchy_ancestor_count","hierarchy_descendant_count","hierarchy_weak_component_size"]
def main() -> None:
    p=argparse.ArgumentParser();p.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[2]);a=p.parse_args();root=a.project.resolve()
    dataset_path=root/"rtl_cad/dataset/processed/measured_fault_dataset.csv"
    if not dataset_path.exists():
        raise SystemExit(
            "Measured dataset not found. First run a Verilator campaign that writes JSON records "
            "to rtl_cad/dataset/raw/, then run: python rtl_cad/scripts/ingest_measurements.py"
        )
    data=pd.read_csv(dataset_path)
    if data.module.nunique()<2: raise SystemExit("Need measurements from at least two modules before ML evaluation.")
    pre=ColumnTransformer([("num",SimpleImputer(strategy="median"),FEATURES)])
    train,test=next(GroupShuffleSplit(n_splits=1,test_size=.33,random_state=42).split(data,groups=data["module"]))
    clf=Pipeline([("pre",pre),("model",RandomForestClassifier(n_estimators=300,random_state=42,class_weight="balanced"))])
    clf.fit(data.iloc[train][FEATURES],data.iloc[train]["fault_impact_class"]); pred=clf.predict(data.iloc[test][FEATURES])
    reg=Pipeline([("pre",pre),("model",RandomForestRegressor(n_estimators=300,random_state=42))])
    reg.fit(data.iloc[train][FEATURES],data.iloc[train]["line_coverage"]); coverage_pred=reg.predict(data.iloc[test][FEATURES])
    out=root/"rtl_cad/results/ml";out.mkdir(parents=True,exist_ok=True)
    predictions = data.iloc[test][["experiment_id", "module", "fault_type", "fault_impact_class"]].copy()
    predictions["predicted_fault_impact_class"] = pred
    # Retain paired, held-out regression evidence so the visualisation stage can
    # show actual-versus-predicted coverage.  These are evaluation outputs, not
    # features used by either model.
    predictions["observed_line_coverage"] = data.iloc[test]["line_coverage"].to_numpy()
    predictions["predicted_line_coverage"] = coverage_pred
    predictions.to_csv(out / "held_out_predictions.csv", index=False)
    (out/"metrics.json").write_text(json.dumps({"held_out_modules":sorted(data.iloc[test].module.unique()),"model":"Random Forest static RTL plus controlled safety and extracted hierarchy feature baseline","classification":classification_report(data.iloc[test]["fault_impact_class"],pred,output_dict=True,zero_division=0),"coverage_mae":mean_absolute_error(data.iloc[test]["line_coverage"],coverage_pred),"pre_run_feature_groups":["fault variant and seed-derived physical fault profile","static RTL structure","controlled-harness safety graph features","selected-corpus direct-instantiation hierarchy features"],"training_protocol":{"split":"GroupShuffleSplit by module","random_state":42,"test_fraction":0.33,"classifier":"RandomForestClassifier(n_estimators=300, class_weight=balanced)","regressor":"RandomForestRegressor(n_estimators=300)","label":"fault_impact_class derived only from measured Verilator alert/reset/depth observables","leakage_control":"Seed identifier, coverage, alert, reset, propagation, runtime outcome fields are excluded from model inputs. Only seed-derived pre-run physical profile parameters are used."},"hierarchy_provenance":"Selected OpenTitan RTL corpus static lexical direct-instantiation scan; not an elaborated full-SoC netlist.","research_caution":"Controlled benchmark result only. The controlled safety graph is a research mapping; hierarchy is selected-corpus static extraction. Do not report this as OpenTitan IP functional verification, ISO 26262 compliance, or a certification result."},indent=2))
    joblib.dump(clf,out/"fault_impact_rf.joblib");joblib.dump(reg,out/"coverage_rf.joblib")
    print(f"ML evaluation complete. Held-out modules: {sorted(data.iloc[test].module.unique())}")
if __name__=="__main__": main()
