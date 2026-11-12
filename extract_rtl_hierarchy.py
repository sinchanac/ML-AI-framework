"""Extract a selected-corpus RTL module-instantiation graph.

This intentionally transparent extractor scans only the SystemVerilog files
already listed in ``rtl_cad/catalog.json``.  It links an instantiation only
when its module type is defined in that selected corpus.  It does *not*
elaborate parameters, generate blocks, libraries, or a complete OpenTitan SoC.
The emitted provenance makes that boundary explicit.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict, deque
from pathlib import Path

import pandas as pd

MODULE_BLOCK_RE = re.compile(
    r"\bmodule\s+([A-Za-z_][A-Za-z0-9_]*)\b(.*?)\bendmodule\b", re.DOTALL
)
INSTANTIATION_RE = re.compile(
    r"^\s*([A-Za-z_][A-Za-z0-9_:]*)\s*"
    r"(?:#\s*\((?:[^()]|\([^()]*\))*\)\s*)?"
    r"([A-Za-z_][A-Za-z0-9_]*)\s*\(",
    re.MULTILINE,
)
SCOPE = "selected_open_source_rtl_static_lexical_instantiation_scan_not_elaborated_soc_netlist"


def strip_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    return re.sub(r"//[^\n]*", "", text)


def descendants(start: str, adjacency: dict[str, list[str]]) -> int:
    seen: set[str] = set()
    queue = deque(adjacency[start])
    while queue:
        node = queue.popleft()
        if node in seen:
            continue
        seen.add(node)
        queue.extend(adjacency[node])
    return len(seen)


def ancestors(start: str, incoming: dict[str, list[str]]) -> int:
    return descendants(start, incoming)


def weak_component_size(start: str, adjacency: dict[str, list[str]], incoming: dict[str, list[str]]) -> int:
    seen: set[str] = set()
    queue = deque([start])
    while queue:
        node = queue.popleft()
        if node in seen:
            continue
        seen.add(node)
        queue.extend(adjacency[node])
        queue.extend(incoming[node])
    return len(seen)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    project = args.project.resolve()
    structural = pd.read_csv(project / "rtl_cad/dataset/structural/rtl_structural_features.csv")
    modules = set(structural["module"].astype(str))
    target_by_module = structural.drop_duplicates("module").set_index("module")["target"].to_dict()
    source_by_module = structural.drop_duplicates("module").set_index("module")["source_file"].to_dict()
    adjacency: dict[str, list[str]] = defaultdict(list)
    incoming: dict[str, list[str]] = defaultdict(list)
    edges: list[dict[str, str]] = []

    for parent, source in sorted(source_by_module.items()):
        text = strip_comments(Path(source).read_text(errors="replace"))
        for defined_module, block in MODULE_BLOCK_RE.findall(text):
            if defined_module != parent:
                continue
            for module_type, instance_name in INSTANTIATION_RE.findall(block):
                child = module_type.split("::")[-1]
                if child in modules and child != parent and child not in adjacency[parent]:
                    adjacency[parent].append(child)
                    incoming[child].append(parent)
                    edges.append({
                        "source_module": parent,
                        "target_module": child,
                        "instance_name": instance_name,
                        "relation": "rtl_direct_instantiation",
                        "provenance": SCOPE,
                    })

    rows = []
    for module in sorted(modules):
        rows.append({
            "module": module,
            "target": target_by_module[module],
            "hierarchy_in_degree": len(incoming[module]),
            "hierarchy_out_degree": len(adjacency[module]),
            "hierarchy_ancestor_count": ancestors(module, incoming),
            "hierarchy_descendant_count": descendants(module, adjacency),
            "hierarchy_weak_component_size": weak_component_size(module, adjacency, incoming),
            "hierarchy_mapping_scope": SCOPE,
        })

    output = project / "rtl_cad/dataset/hierarchy"
    output.mkdir(parents=True, exist_ok=True)
    fields = ["source_module", "target_module", "instance_name", "relation", "provenance"]
    with (output / "rtl_module_hierarchy_edges.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(edges)
    pd.DataFrame(rows).to_csv(output / "rtl_module_hierarchy_features.csv", index=False)
    (output / "rtl_module_hierarchy.json").write_text(json.dumps({
        "graph_type": "directed_module_instantiation",
        "scope": SCOPE,
        "node_count": len(rows),
        "edge_count": len(edges),
        "nodes": rows,
        "edges": edges,
    }, indent=2) + "\n")
    print(f"Extracted selected RTL hierarchy: {len(rows)} modules, {len(edges)} direct instantiation edges.")


if __name__ == "__main__":
    main()
