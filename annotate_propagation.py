"""Turn measured alert/reset observables into controlled graph propagation paths."""
from __future__ import annotations
import argparse,json
from pathlib import Path
import pandas as pd
def path_for(row):
    path=[row['module']]
    if bool(row['alert_seen']) and path[-1]!='alert_handler':path.append('alert_handler')
    if bool(row['reset_seen']):
        if path[-1]!='alert_handler':path.append('alert_handler')
        path.append('safe_state_controller')
    return path
def main():
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]);a=p.parse_args();root=a.project.resolve();files=sorted((root/'rtl_cad/dataset/raw').glob('*.json'))
    if not files:raise SystemExit('No measured JSON records found. Run the campaign first.')
    rows=[]
    for file in files:
        row=json.loads(file.read_text())
        if row.get('measurement_source')!='VERILATOR':raise ValueError(f'{file.name} is not a Verilator record')
        path=path_for(row);rows.append({'experiment_id':row['experiment_id'],'source_node':row['module'],'fault_type':row['fault_type'],'alert_seen':bool(row['alert_seen']),'reset_seen':bool(row['reset_seen']),'measured_propagation_depth':int(row['propagation_depth']),'graph_propagation_path':json.dumps(path),'graph_propagation_hops':max(0,len(path)-1),'reaches_safe_state':int(path[-1]=='safe_state_controller'),'propagation_mapping_scope':'controlled_harness_mapping'})
    out=root/'rtl_cad/dataset/propagation';out.mkdir(parents=True,exist_ok=True);pd.DataFrame(rows).to_csv(out/'measured_propagation_events.csv',index=False);print(f'Annotated {len(rows)} measured propagation paths.')
if __name__=='__main__':main()
