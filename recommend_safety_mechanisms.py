"""Generate transparent candidate safety-mechanism recommendations."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import pandas as pd
def main():
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]);a=p.parse_args();root=a.project.resolve();dataset=root/'rtl_cad/dataset/processed/measured_fault_dataset.csv'
    if not dataset.exists():raise SystemExit('Measured dataset not found. Run ingest_measurements.py first.')
    catalog=json.loads((root/'rtl_cad/mechanism_catalog.json').read_text())['mechanisms'];rows=[]
    for record in pd.read_csv(dataset).to_dict('records'):
        for mechanism in catalog:
            if record['module'] not in mechanism['applies_to'] or (mechanism['faults'] and record['fault_type'] not in mechanism['faults']):continue
            if mechanism['id']=='safe_state_reaction_review' and record['fault_impact_class']!='high':continue
            rows.append({'experiment_id':record['experiment_id'],'module':record['module'],'fault_type':record['fault_type'],'fault_impact_class':record['fault_impact_class'],'mechanism_id':mechanism['id'],'candidate_purpose':mechanism['purpose'],'recommendation_basis':f"module={record['module']}; fault={record['fault_type']}; impact={record['fault_impact_class']}",'recommendation_scope':'ISO_26262_guided_research_candidate_not_compliance_claim'})
    out=root/'rtl_cad/results/recommendations';out.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(out/'safety_mechanism_recommendations.csv',index=False);(out/'recommendation_scope.json').write_text(json.dumps({'scope':'Explainable candidate mechanisms only. Engineering validation, diagnostic-coverage arguments and ISO 26262 work products remain required.','catalog_source':'rtl_cad/mechanism_catalog.json'},indent=2));print(f'Wrote {len(rows)} candidate safety-mechanism recommendations.')
if __name__=='__main__':main()
