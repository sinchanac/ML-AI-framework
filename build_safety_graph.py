"""Build a typed safety graph and pre-run graph features for the research flow."""
from __future__ import annotations
import argparse, csv, json
from collections import defaultdict, deque
from pathlib import Path
import pandas as pd
def shortest_distance(adjacency, source, target):
    queue=deque([(source,0)]); seen={source}
    while queue:
        node,distance=queue.popleft()
        if node==target:return distance
        for nxt in adjacency[node]:
            if nxt not in seen: seen.add(nxt);queue.append((nxt,distance+1))
    return None
def main():
    p=argparse.ArgumentParser();p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]);a=p.parse_args();root=a.project.resolve()
    graph=json.loads((root/'rtl_cad/safety_architecture.json').read_text()); adjacency=defaultdict(list); incoming=defaultdict(list)
    for edge in graph['edges']:adjacency[edge['source']].append(edge['target']);incoming[edge['target']].append(edge['source'])
    structural=pd.read_csv(root/'rtl_cad/dataset/structural/rtl_structural_features.csv'); cols=['source_lines','always_ff_blocks','if_statements','case_statements','instance_candidates']; complexity=structural.groupby('target')[cols].sum();rows=[]
    for node in graph['nodes']:
        node_id=node['id'];distance=shortest_distance(adjacency,node_id,'safe_state_controller'); row={'node':node_id,'node_kind':node['kind'],'role':node['role'],'graph_in_degree':len(incoming[node_id]),'graph_out_degree':len(adjacency[node_id]),'graph_safe_state_distance':distance if distance is not None else -1,'graph_reaches_safe_state':int(distance is not None),'graph_mapping_scope':'controlled_harness_mapping'}
        values=complexity.loc[node_id] if node_id in complexity.index else pd.Series(0,index=cols)
        for key,value in values.items():row[f'graph_rtl_{key}']=int(value)
        rows.append(row)
    out=root/'rtl_cad/dataset/graph';out.mkdir(parents=True,exist_ok=True);(out/'safety_graph.json').write_text(json.dumps(graph,indent=2))
    with (out/'safety_graph_edges.csv').open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=['source','target','relation','provenance']);w.writeheader();w.writerows(graph['edges'])
    pd.DataFrame(rows).to_csv(out/'safety_graph_features.csv',index=False);print(f"Built controlled safety graph with {len(graph['nodes'])} nodes and {len(graph['edges'])} typed edges.")
if __name__=='__main__':main()
