"""Generate final-corpus seed, LOMO comparison, KPI and recommendation evidence."""
from __future__ import annotations
import argparse, json, os
from pathlib import Path
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / "results/.matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import f1_score, mean_absolute_error
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
try:
    from rtl_cad.scripts.train_models import FEATURES
except ModuleNotFoundError:
    from train_models import FEATURES

SCOPE="Controlled cross-design RTL research evidence only; not ISO 26262 compliance, diagnostic coverage, production generalisation or certification evidence."

def classifiers():
    return {"Dummy most frequent":Pipeline([("i",SimpleImputer(strategy="median")),("m",DummyClassifier(strategy="most_frequent"))]),"Logistic regression":Pipeline([("i",SimpleImputer(strategy="median")),("s",StandardScaler()),("m",LogisticRegression(max_iter=3000,class_weight="balanced",random_state=42))]),"Random Forest":Pipeline([("i",SimpleImputer(strategy="median")),("m",RandomForestClassifier(n_estimators=300,class_weight="balanced",random_state=42))])}
def regressors():
    return {"Dummy mean":Pipeline([("i",SimpleImputer(strategy="median")),("m",DummyRegressor(strategy="mean"))]),"Ridge":Pipeline([("i",SimpleImputer(strategy="median")),("s",StandardScaler()),("m",Ridge(alpha=1.0))]),"Random Forest":Pipeline([("i",SimpleImputer(strategy="median")),("m",RandomForestRegressor(n_estimators=300,random_state=42))])}

def write_seed(data, out):
    cols=["experiment_id","module","design_family","fault_type","seed","injection_cycle","fault_duration","fault_magnitude","bit_index","alert_cycle","reset_cycle","alert_seen","reset_seen","propagation_depth","fault_impact_class","line_coverage","toggle_coverage"]
    x=data[cols].copy(); x["alert_latency_cycles"]=x.alert_cycle-x.injection_cycle; x.loc[x.alert_cycle<0,"alert_latency_cycles"]=pd.NA
    x["reset_latency_cycles"]=x.reset_cycle-x.injection_cycle; x.loc[x.reset_cycle<0,"reset_latency_cycles"]=pd.NA
    s=x.groupby(["module","fault_type"],as_index=False).agg(runs=("experiment_id","size"),unique_injection_cycles=("injection_cycle","nunique"),unique_durations=("fault_duration","nunique"),unique_magnitudes=("fault_magnitude","nunique"),unique_bit_indices=("bit_index","nunique"),high_rate=("fault_impact_class",lambda v:float((v=="high").mean())),mean_alert_latency_cycles=("alert_latency_cycles","mean"),mean_reset_latency_cycles=("reset_latency_cycles","mean"),mean_line_coverage=("line_coverage","mean"))
    out.mkdir(parents=True,exist_ok=True); x.to_csv(out/"final_seed_profile_measurements.csv",index=False); s.to_csv(out/"final_seed_sensitivity_summary.csv",index=False); x[x.seed.isin([1,5])].sort_values(["module","fault_type","seed"]).to_csv(out/"final_seed_1_vs_5_trace_table.csv",index=False)
    return x,s

def compare(data,out):
    missing=[f for f in FEATURES if f not in data]
    if missing: raise ValueError("Missing features: "+", ".join(missing))
    rows=[]; logo=LeaveOneGroupOut()
    for fold,(tr,te) in enumerate(logo.split(data,groups=data.module),1):
        held=data.iloc[te].module.iloc[0]
        for name,m in classifiers().items():
            m.fit(data.iloc[tr][FEATURES],data.iloc[tr].fault_impact_class); y=m.predict(data.iloc[te][FEATURES]); rows.append({"fold":fold,"held_out_module":held,"task":"impact_classification","model":name,"macro_f1":f1_score(data.iloc[te].fault_impact_class,y,average="macro",zero_division=0),"mae_pp":None})
        for name,m in regressors().items():
            m.fit(data.iloc[tr][FEATURES],data.iloc[tr].line_coverage); y=m.predict(data.iloc[te][FEATURES]); rows.append({"fold":fold,"held_out_module":held,"task":"coverage_regression","model":name,"macro_f1":None,"mae_pp":mean_absolute_error(data.iloc[te].line_coverage,y)})
    detailed=pd.DataFrame(rows); summary=detailed.groupby(["task","model"],as_index=False).agg(folds=("fold","nunique"),mean_macro_f1=("macro_f1","mean"),std_macro_f1=("macro_f1","std"),mean_mae_pp=("mae_pp","mean"),std_mae_pp=("mae_pp","std")); out.mkdir(parents=True,exist_ok=True); detailed.to_csv(out/"final_lomo_model_comparison_folds.csv",index=False); summary.to_csv(out/"final_lomo_model_comparison_summary.csv",index=False); return summary

def recommend(queue,taxonomy,out):
    rows=[]
    for r in queue.to_dict("records"):
        for m in taxonomy["mechanisms"]:
            if r["target"] in m["applies_to"] and (not m["faults"] or r["fault_type"] in m["faults"]): rows.append({"analysis_rank":int(r["analysis_rank"]),"target":r["target"],"fault_type":r["fault_type"],"campaign_state":r["campaign_state"],"priority_score":float(r["evidence_enriched_priority_score"]),"ml_evidence_state":r["ml_evidence_state"],"mechanism_id":m["id"],"candidate_purpose":m["purpose"],"recommendation_scope":SCOPE})
    x=pd.DataFrame(rows).sort_values(["analysis_rank","mechanism_id"]); out.mkdir(parents=True,exist_ok=True); x.to_csv(out/"final_candidate_safety_mechanism_recommendations.csv",index=False); (out/"final_candidate_recommendation_metadata.json").write_text(json.dumps({"scope":SCOPE,"candidate_count":len(x),"taxonomy":"rtl_cad/final_dissertation/safety_mechanism_taxonomy.json"},indent=2)+"\n"); return x

def draw(project,data,seed,models,candidates):
    out=project/"rtl_cad/results/final/figures"; out.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(1,2,figsize=(13,4.8))
    profile=seed.groupby("seed",as_index=False).agg(injection_cycle=("injection_cycle","first"),fault_duration=("fault_duration","first"),fault_magnitude=("fault_magnitude","first"),bit_index=("bit_index","first"))
    ax[0].plot(profile.seed,profile.injection_cycle,marker="o",label="injection cycle")
    ax[0].plot(profile.seed,profile.fault_duration,marker="s",label="duration")
    ax[0].plot(profile.seed,profile.fault_magnitude,marker="^",label="magnitude")
    ax[0].plot(profile.seed,profile.bit_index,marker="D",label="bit index")
    ax[0].set(title="Deterministic fault-profile parameters",xlabel="Deterministic seed",ylabel="Parameter value");ax[0].grid(alpha=.25);ax[0].legend(fontsize=8)
    z=seed.groupby("seed",as_index=False).agg(alert_rate=("alert_seen","mean"),reset_rate=("reset_seen","mean"));ax[1].plot(z.seed,z.alert_rate,marker="o",label="alert observed");ax[1].plot(z.seed,z.reset_rate,marker="s",label="reset observed");ax[1].set(title="Measured response rate by seed",xlabel="Deterministic seed",ylabel="Fraction of fault groups",ylim=(-.05,1.05));ax[1].grid(alpha=.25);ax[1].legend()
    fig.suptitle("Final corpus seed sensitivity",fontweight="bold");fig.text(.5,.01,"A seed selects a reproducible injection profile; it is not an ML input or an independent statistical sample.",ha="center",fontsize=8);fig.tight_layout(rect=(0,.05,1,.93));fig.savefig(out/"final_seed_sensitivity.png",dpi=180);plt.close(fig)
    c=models[models.task=="impact_classification"];r=models[models.task=="coverage_regression"];fig,ax=plt.subplots(1,2,figsize=(12.5,4.6));ax[0].bar(c.model,c.mean_macro_f1,color=["#9AA7B1","#4A90B8","#287C72"]);ax[0].set(title="LOMO classification",ylabel="Mean macro F1",ylim=(0,1));ax[1].bar(r.model,r.mean_mae_pp,color=["#9AA7B1","#4A90B8","#287C72"]);ax[1].set(title="LOMO coverage regression",ylabel="Mean MAE percentage points");
    for a in ax:a.tick_params(axis="x",rotation=15);a.grid(axis="y",alpha=.25)
    fig.suptitle("Cross-module model comparison",fontweight="bold");fig.text(.5,.01,SCOPE,ha="center",fontsize=7);fig.tight_layout(rect=(0,.06,1,.92));fig.savefig(out/"final_lomo_model_comparison.png",dpi=180);plt.close(fig)
    fig,ax=plt.subplots(2,3,figsize=(13.5,8.4));a=ax.ravel();data.groupby("module").size().sort_values().plot(kind="bar",ax=a[0],color="#2B6F9C",title="Completed runs by target");data.fault_impact_class.value_counts().reindex(["high","medium","low"],fill_value=0).plot(kind="bar",ax=a[1],color=["#C0504D","#EDB34A","#70AD47"],title="Observed impact labels");data.groupby("module").line_coverage.mean().sort_values().plot(kind="bar",ax=a[2],color="#4A90B8",title="Mean line coverage");pd.read_csv(project/"rtl_cad/results/final/ml/final_leave_one_module_out_metrics.csv").set_index("held_out_module").macro_f1.sort_values().plot(kind="bar",ax=a[3],color="#287C72",title="LOMO Random Forest macro F1");candidates.mechanism_id.value_counts().sort_values().plot(kind="barh",ax=a[4],color="#7654A6",title="Rule-based candidate mechanisms");q=pd.read_csv(project/"rtl_cad/results/final/prioritisation/safety_analysis_activity_queue.csv").head(10);a[5].barh((q.target+" / "+q.fault_type).iloc[::-1],q.evidence_enriched_priority_score.iloc[::-1],color="#D9822B");a[5].set(title="Top ten review activities",xlim=(0,1));a[5].tick_params(axis="y",labelsize=6)
    for x in a:x.grid(alpha=.18)
    fig.suptitle("Final dissertation KPI dashboard",fontweight="bold",fontsize=15);fig.text(.5,.01,"Derived from the 216-record controlled corpus; OOF values come from module-held-out prediction.",ha="center",fontsize=8);fig.tight_layout(rect=(0,.04,1,.94));fig.savefig(out/"final_kpi_dashboard.png",dpi=180);plt.close(fig)

def draw_evidence_diagnostics(project,data,seed):
    """Create traceable visuals that connect measured runs to ML interpretation."""
    out=project/"rtl_cad/results/final/figures";out.mkdir(parents=True,exist_ok=True)
    # Execution lineage: each box corresponds to a persisted project interface.
    from matplotlib.patches import FancyBboxPatch
    fig,ax=plt.subplots(figsize=(14,6.2));ax.set_xlim(0,14);ax.set_ylim(0,6);ax.axis("off")
    boxes=[(0.3,4.2,2.15,"Selected RTL\nOpenTitan + Ibex"),(3.0,4.2,2.15,"Campaign plan\n216 experiment rows"),(5.7,4.2,2.15,"Verilator harness\nfault injection"),(8.4,4.2,2.15,"Raw JSON, VCD\nand LCOV"),(11.1,4.2,2.15,"Ingestion +\npropagation annotation"),(3.0,1.35,2.15,"Combined dataset\n216 measured rows"),(5.7,1.35,2.15,"LOMO ML\nOOF predictions"),(8.4,1.35,2.15,"Risk-priority\nactivity queue"),(11.1,1.35,2.15,"Rule candidates +\nguarded AI draft")]
    for x,y,w,label in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,0.85,boxstyle="round,pad=0.04,rounding_size=.08",facecolor="#EAF2F8" if y>3 else "#EEF7F2",edgecolor="#28527A",linewidth=1.25))
        ax.text(x+w/2,y+.425,label,ha="center",va="center",fontsize=9,fontweight="bold")
    arrows=[((2.48,4.63),(2.95,4.63)),((5.18,4.63),(5.65,4.63)),((7.88,4.63),(8.35,4.63)),((10.58,4.63),(11.05,4.63)),((12.18,4.15),(4.1,2.27)),((5.18,1.78),(5.65,1.78)),((7.88,1.78),(8.35,1.78)),((10.58,1.78),(11.05,1.78))]
    for (x1,y1),(x2,y2) in arrows: ax.annotate("",xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle="->",lw=1.5,color="#4D6475"))
    ax.text(7,.45,"Measured simulator outputs remain distinct from declared graph annotations and downstream ML / AI interpretation.",ha="center",fontsize=9,color="#334E68")
    ax.set_title("Execution evidence lineage from RTL to review decision",fontweight="bold",fontsize=15,pad=14)
    fig.tight_layout();fig.savefig(out/"final_execution_evidence_lineage.png",dpi=180,bbox_inches="tight");plt.close(fig)

    # Response matrix provides a compact view of measured/derived outputs for every fault family.
    response=data.groupby(["module","fault_type"],as_index=False).agg(high_impact_rate=("fault_impact_class",lambda x:(x=="high").mean()),alert_rate=("alert_seen","mean"),reset_rate=("reset_seen","mean"),mean_propagation_depth=("propagation_depth","mean")).sort_values(["module","fault_type"])
    labels=(response.module+"\n"+response.fault_type).tolist(); metrics=["high_impact_rate","alert_rate","reset_rate"]
    fig,(ax,depth_ax)=plt.subplots(1,2,figsize=(13.8,7.8),gridspec_kw={"width_ratios":[1.35,1]})
    image=ax.imshow(response[metrics].to_numpy(),vmin=0,vmax=1,cmap="YlOrRd",aspect="auto")
    ax.set_xticks(range(3),["High-impact\nrate","Alert\nrate","Reset\nrate"]);ax.set_yticks(range(len(labels)),labels,fontsize=7)
    for i in range(len(response)):
        for j in range(3): ax.text(j,i,f"{response.iloc[i][metrics[j]]:.2f}",ha="center",va="center",fontsize=7)
    fig.colorbar(image,ax=ax,fraction=.045,pad=.03,label="Measured fraction")
    depth_ax.barh(range(len(response)),response.mean_propagation_depth,color="#4A90B8")
    depth_ax.set_yticks(range(len(labels)),labels,fontsize=7);depth_ax.invert_yaxis();depth_ax.set_xlabel("Mean annotated propagation depth");depth_ax.grid(axis="x",alpha=.25)
    fig.suptitle("Fault-response matrix across the completed controlled corpus",fontweight="bold",fontsize=15)
    fig.text(.5,.012,"Alert/reset and impact rate are derived from recorded campaign outcomes; propagation depth is a declared graph annotation.",ha="center",fontsize=8)
    fig.tight_layout(rect=(0,.04,1,.94));fig.savefig(out/"final_fault_response_matrix.png",dpi=180);plt.close(fig)

    # OOF diagnostics must use only the predictions generated by held-out module folds.
    oof=pd.read_csv(project/"rtl_cad/results/final/ml/final_oof_predictions.csv")
    classes=["low","medium","high"]
    matrix=pd.crosstab(pd.Categorical(oof.observed_fault_impact_class,categories=classes),pd.Categorical(oof.predicted_fault_impact_class,categories=classes),dropna=False).reindex(index=classes,columns=classes,fill_value=0)
    fig,ax=plt.subplots(figsize=(6.5,5.6));im=ax.imshow(matrix.to_numpy(),cmap="Blues")
    ax.set_xticks(range(3),classes);ax.set_yticks(range(3),classes);ax.set_xlabel("Held-out predicted impact class");ax.set_ylabel("Observed impact class")
    for i in range(3):
        for j in range(3):ax.text(j,i,str(int(matrix.iloc[i,j])),ha="center",va="center",fontsize=13,color="white" if matrix.iloc[i,j]>matrix.to_numpy().max()/2 else "black")
    fig.colorbar(im,ax=ax,label="OOF record count");ax.set_title("Out-of-fold impact-class confusion matrix",fontweight="bold")
    fig.text(.5,.01,"All 216 predictions are produced by models that did not train on the corresponding module. Class imbalance is visible in the row totals.",ha="center",fontsize=8,wrap=True)
    fig.tight_layout(rect=(0,.06,1,1));fig.savefig(out/"final_oof_confusion_matrix.png",dpi=180);plt.close(fig)

    fig,ax=plt.subplots(figsize=(7.3,6.1));palette={"OpenTitan":"#287C72","Ibex":"#7654A6"}
    for family,x in oof.groupby("design_family"):
        ax.scatter(x.observed_line_coverage,x.predicted_line_coverage,label=str(family).title(),s=32,alpha=.78,color=palette.get(str(family).title(),"#4A90B8"),edgecolor="white",linewidth=.35)
    lo=min(oof.observed_line_coverage.min(),oof.predicted_line_coverage.min());hi=max(oof.observed_line_coverage.max(),oof.predicted_line_coverage.max())
    ax.plot([lo,hi],[lo,hi],"--",color="#444",label="Perfect prediction")
    mae=mean_absolute_error(oof.observed_line_coverage,oof.predicted_line_coverage)
    ax.set(xlabel="Measured line coverage percentage",ylabel="OOF predicted line coverage percentage",title="Held-out coverage regression diagnostic")
    ax.text(.03,.95,f"Overall OOF MAE: {mae:.2f} percentage points",transform=ax.transAxes,va="top",fontsize=9,bbox={"facecolor":"white","alpha":.85,"edgecolor":"#AAB7C4"})
    ax.legend();ax.grid(alpha=.25);fig.tight_layout();fig.savefig(out/"final_oof_coverage_scatter.png",dpi=180);plt.close(fig)

    # Seed-1 vs seed-5 timing is an interpretable trace summary, not a replacement for VCD inspection.
    rows=[]
    for module,sub in seed.groupby("module"):
        fault=sorted(sub.fault_type.unique())[0]
        rows.append(sub[(sub.fault_type==fault)&(sub.seed.isin([1,5]))])
    timing=pd.concat(rows).sort_values(["module","seed"]).reset_index(drop=True)
    fig,ax=plt.subplots(figsize=(12.5,6.4))
    ymax=len(timing)-1
    for idx,r in timing.iterrows():
        y=ymax-idx; end=max(r.injection_cycle,(r.alert_cycle if r.alert_cycle>=0 else r.injection_cycle),(r.reset_cycle if r.reset_cycle>=0 else r.injection_cycle))+1
        ax.hlines(y,r.injection_cycle,end,color="#9AA7B1",lw=2)
        ax.plot(r.injection_cycle,y,"ko",label="Injection" if idx==0 else "")
        if r.alert_cycle>=0:ax.plot(r.alert_cycle,y,"o",color="#287C72",label="Alert observed" if idx==0 else "")
        if r.reset_cycle>=0:ax.plot(r.reset_cycle,y,"s",color="#C0504D",label="Reset observed" if idx==0 else "")
    ax.set_yticks(range(len(timing)),[(f"{r.module} / {r.fault_type} / seed {int(r.seed)}") for _,r in timing.iloc[::-1].iterrows()],fontsize=8)
    ax.set(xlabel="Simulation cycle",title="Representative seed 1 and seed 5 event timing across targets");ax.grid(axis="x",alpha=.25);ax.legend(ncol=3,loc="lower right")
    fig.text(.5,.01,"One fault family per target is shown to compare reproducible profiles. Inspect the associated VCD files for signal-level waveform detail.",ha="center",fontsize=8)
    fig.tight_layout(rect=(0,.04,1,1));fig.savefig(out/"final_seed_1_vs_5_timing.png",dpi=180);plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument("--project",type=Path,default=Path(__file__).resolve().parents[2]);a=p.parse_args();root=a.project.resolve();data=pd.read_csv(root/"rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv")
    if len(data)!=216 or data.module.nunique()!=6:raise SystemExit("Expected 216 completed records across six targets. Run ibex-evidence first.")
    seed,_=write_seed(data,root/"rtl_cad/results/final/seed_sensitivity");models=compare(data,root/"rtl_cad/results/final/ml_comparison");queue=pd.read_csv(root/"rtl_cad/results/final/prioritisation/safety_analysis_activity_queue.csv");taxonomy=json.loads((root/"rtl_cad/final_dissertation/safety_mechanism_taxonomy.json").read_text());candidates=recommend(queue,taxonomy,root/"rtl_cad/results/final/recommendations");draw(root,data,seed,models,candidates);draw_evidence_diagnostics(root,data,seed);summary={"records":len(data),"modules":int(data.module.nunique()),"seed_profiles":int(seed.seed.nunique()),"lomo_model_summaries":len(models),"candidate_recommendations":len(candidates),"scope":SCOPE};(root/"rtl_cad/results/final/final_analytics_summary.json").write_text(json.dumps(summary,indent=2)+"\n");print(f"Final analytics complete: {len(data)} records, {len(models)} LOMO model summaries, {len(candidates)} candidate recommendations.")
if __name__=="__main__":main()
