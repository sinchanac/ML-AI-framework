"""Validate the version-controlled safety-scope JSON before export."""

from __future__ import annotations

import json
from pathlib import Path

from safety.sm_types import VALID_STATUSES, get_sm_type


REQUIRED_NODE_FIELDS = {"id", "type", "rtl_reference", "asil_target", "failure_modes", "safety_mechanisms"}


def load_and_validate(path: str | Path) -> dict:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_design_document(data)
    return data


def validate_design_document(data: dict) -> None:
    if not isinstance(data.get("metadata"), dict):
        raise ValueError("metadata must be an object.")
    if data["metadata"].get("synthetic") is not False:
        raise ValueError("This scope must explicitly declare synthetic: false.")
    nodes = data.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("nodes must be a non-empty list.")

    node_ids = set()
    for node in nodes:
        missing = REQUIRED_NODE_FIELDS - node.keys()
        if missing:
            raise ValueError(f"Node {node.get('id', '<unknown>')} is missing {sorted(missing)}")
        if node["id"] in node_ids:
            raise ValueError(f"Duplicate node id: {node['id']}")
        node_ids.add(node["id"])
        if node["asil_target"] not in {"QM", "A", "B", "C", "D"}:
            raise ValueError(f"Invalid ASIL target for {node['id']}")
        if not node["failure_modes"] or not node["safety_mechanisms"]:
            raise ValueError(f"Node {node['id']} must have failure modes and candidate mechanisms.")
        for mechanism in node["safety_mechanisms"]:
            required = {"code", "category", "status", "rationale", "evidence"}
            if required - mechanism.keys():
                raise ValueError(f"Incomplete mechanism on {node['id']}")
            expected = get_sm_type(mechanism["code"])
            if mechanism["category"] != expected.category:
                raise ValueError(f"Category mismatch for {mechanism['code']} on {node['id']}")
            if mechanism["status"] not in VALID_STATUSES:
                raise ValueError(f"Invalid mechanism status on {node['id']}")
        coverage = node.get("diagnostic_coverage_claim")
        if coverage is not None and not 0 <= coverage <= 1:
            raise ValueError(f"Coverage must be null or within [0, 1] for {node['id']}")

    for edge in data.get("edges", []):
        if edge.get("source") not in node_ids or edge.get("target") not in node_ids:
            raise ValueError(f"Invalid edge endpoints: {edge}")
