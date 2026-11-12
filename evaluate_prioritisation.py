"""Quantify whether graph/ML priority queues find observed high-impact cases early."""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / "results/.matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

KS=(10,25,50)
def metrics(frame: pd.DataFrame, k: int) -> dict[str,float]:
    y=frame["is_high"].astype(int).to_numpy(); top=y[:min(k,len(y))]; total=y.sum()
    discounts=np.log2(np.arange(2,len(top)+2)); dcg=float((top/discounts).sum()); ideal=np.ones(min(int(total),len(top))); idcg=float((ideal/discounts).sum())
    return {"precision_at_k":float(top.mean()),"recall_at_k":float(top.sum()/total) if total else 0.0,"ndcg_at_k":dcg/idcg if idcg else 0.0,"runs_to_first_high":float(np.flatnonzero(y)[0]+1) if y.any() else float("nan")}
def score_rows(data:pd.DataFrame, method:str, rng:np.random.Generator|None=None)->pd.DataFrame:
    if method=="combined": return data.sort_values(["combined_score","seed"],ascending=[False,True])
    if method=="graph_only": return data.sort_values(["graph_score","seed"],ascending=[False,True])
    if method=="ml_only": return data.sort_values(["predicted_high_probability","seed"],ascending=[False,True])
    assert rng is not None; return data.iloc[rng.permutation(len(data))]
def main()->None:
    parser=argparse.ArgumentParser();parser.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[2]);parser.add_argument("--random-trials",type=int,default=200);args=parser.parse_args();root=args.project.resolve()
    queue=pd.read_csv(root/"rtl_cad/results/final/prioritisation/safety_analysis_activity_queue.csv")
    oof=pd.read_csv(root/"rtl_cad/results/final/ml/final_oof_predictions.csv")
    measured=pd.read_csv(root/"rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv")
    data=oof.merge(measured[["experiment_id","seed"]],on="experiment_id",validate="one_to_one").merge(queue[["target","fault_type","evidence_enriched_priority_score","structural_priority_score"]],left_on=["module","fault_type"],right_on=["target","fault_type"],validate="many_to_one")
    data=data.rename(columns={"evidence_enriched_priority_score":"combined_score","structural_priority_score":"graph_score"});data["is_high"]=data["observed_fault_impact_class"].eq("high")
    rows=[]
    for method in ("combined","graph_only","ml_only"):
        ordered=score_rows(data,method)
        for k in KS: rows.append({"method":method,"trial":0,"k":k,**metrics(ordered,k)})
    rng=np.random.default_rng(20261108)
    for trial in range(1,args.random_trials+1):
        ordered=score_rows(data,"random",rng)
        for k in KS: rows.append({"method":"random","trial":trial,"k":k,**metrics(ordered,k)})
    all_metrics=pd.DataFrame(rows); summary=all_metrics.groupby(["method","k"],as_index=False).agg(precision_at_k=("precision_at_k","mean"),recall_at_k=("recall_at_k","mean"),ndcg_at_k=("ndcg_at_k","mean"),runs_to_first_high=("runs_to_first_high","mean"),random_trials=("trial","count"))
    out=root/"rtl_cad/results/final/prioritisation";out.mkdir(parents=True,exist_ok=True);all_metrics.to_csv(out/"prioritisation_evaluation_trials.csv",index=False);summary.to_csv(out/"prioritisation_evaluation_summary.csv",index=False)
    fig,axes=plt.subplots(1,2,figsize=(12,4.8));palette={"combined":"#17365D","ml_only":"#287C72","graph_only":"#4A9B45","random":"#999999"}
    labels={"combined":"combined", "ml_only":"ML-only", "graph_only":"structural graph-only", "random":"random"}
    for method in ("combined","ml_only","graph_only","random"):
        s=summary[summary.method==method];axes[0].plot(s.k,s.precision_at_k,marker="o",label=labels[method],color=palette[method]);axes[1].plot(s.k,s.ndcg_at_k,marker="o",label=labels[method],color=palette[method])
    axes[0].set(title="Observed high-impact precision",xlabel="Top-K simulation cases",ylabel="Precision@K",ylim=(0,1.05));axes[1].set(title="Ranking quality against observed impact",xlabel="Top-K simulation cases",ylabel="NDCG@K",ylim=(0,1.05))
    for ax in axes: ax.grid(alpha=.25);ax.legend()
    fig.suptitle("Safety-analysis prioritisation evaluation",fontweight="bold");fig.text(.5,.01,"Observed labels are completed controlled-harness outcomes. Random is the mean of deterministic shuffled trials; this is a small research corpus, not a certification metric.",ha="center",fontsize=8);fig.tight_layout(rect=(0,.05,1,.94));fig.savefig(root/"rtl_cad/results/final/figures/prioritisation_evaluation.png",dpi=180);plt.close(fig)
    random_p50=float(summary[(summary.method=="random")&(summary.k==50)].precision_at_k.iloc[0]); combined_p50=float(summary[(summary.method=="combined")&(summary.k==50)].precision_at_k.iloc[0]); ml_p50=float(summary[(summary.method=="ml_only")&(summary.k==50)].precision_at_k.iloc[0])
    interpretation=("The current corpus is high-impact-heavy, so random Precision@50 is already high. ML-only ranking is above random at K=50, while the combined queue is below random and requires calibration before any efficiency claim. Add balanced no-effect/low-impact cases and evaluate on an independent design family.")
    (out/"prioritisation_evaluation_metadata.json").write_text(json.dumps({"methods":{"combined":"Graph/complexity/criticality plus held-out ML probability","graph_only":"Graph/complexity/criticality structural score","ml_only":"Held-out ML high-impact probability","random":"200 deterministic random permutations"},"observed_precision_at_50":{"combined":combined_p50,"ml_only":ml_p50,"random":random_p50},"interpretation":interpretation,"scope":"Post-hoc analysis on the same small controlled corpus. It is evidence of prioritisation behaviour, not a claim of production safety effectiveness or certification."},indent=2)+"\n")
    print(f"Evaluated combined, ML-only, graph-only and random queues over {len(data)} completed cases.")
if __name__=="__main__":main()
