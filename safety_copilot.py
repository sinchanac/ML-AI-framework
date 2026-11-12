"""Human-reviewed LLM copilot for evidence-grounded safety-analysis summaries.

The Random Forest models remain the numeric predictors. This script gives an
LLM a small, structured evidence packet and accepts only recommendations from
the approved mechanism taxonomy. It never runs RTL, changes labels, certifies
safety, or makes an autonomous engineering decision.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pandas as pd

SCOPE = "Research copilot output only; human engineering review is required. It is not an ISO 26262 compliance or certification decision."


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def mechanism_candidates(catalog: dict[str, Any], target: str, fault: str) -> list[dict[str, str]]:
    return [item for item in catalog["mechanisms"] if target in item["applies_to"] and (not item["faults"] or fault in item["faults"])]


def evidence_packet(row: dict[str, Any], measured: pd.DataFrame, oof: pd.DataFrame, catalog: dict[str, Any]) -> dict[str, Any]:
    target, fault = row["target"], row["fault_type"]
    records = measured[(measured["module"] == target) & (measured["fault_type"] == fault)]
    prediction = oof[(oof["module"] == target) & (oof["fault_type"] == fault)]
    mechanisms = mechanism_candidates(catalog, target, fault)
    return {
        "target": target, "fault_type": fault, "analysis_rank": int(row["analysis_rank"]),
        "priority_score": round(float(row["evidence_enriched_priority_score"]), 4),
        "priority_basis": row["priority_basis"], "campaign_state": row["campaign_state"],
        "graph": {"in_degree": int(row["graph_in_degree"]), "out_degree": int(row["graph_out_degree"]), "propagation_reach": int(row["graph_propagation_reach"]), "safe_state_distance": int(row["graph_safe_state_distance"])},
        "ml": {"mean_high_probability": None if prediction.empty else round(float(prediction["predicted_high_probability"].mean()), 4), "oof_rows": int(len(prediction))},
        "observed": {"measured_rows": int(len(records)), "alerts": None if records.empty else int(records["alert_seen"].sum()), "resets": None if records.empty else int(records["reset_seen"].sum()), "impact_counts": {} if records.empty else records["fault_impact_class"].value_counts().to_dict()},
        "allowed_mechanisms": mechanisms, "scope": SCOPE,
    }


def deterministic_draft(packet: dict[str, Any]) -> dict[str, Any]:
    ids = [item["id"] for item in packet["allowed_mechanisms"]]
    recommended = ids[:2]
    if packet["observed"]["measured_rows"] == 0:
        action = "Collect the reserved controlled measurement evidence before using an ML-risk score."
    else:
        action = "Review the waveform and coverage evidence, then retain this ranked scenario in the next verification review."
    return {"risk_summary": f"{packet['target']} / {packet['fault_type']} is rank {packet['analysis_rank']} in the controlled safety-analysis queue.", "evidence_used": [f"priority_score={packet['priority_score']}", f"propagation_reach={packet['graph']['propagation_reach']}", f"measured_rows={packet['observed']['measured_rows']}"], "recommended_mechanism_ids": recommended, "next_verification_action": action, "human_review_required": True, "scope_statement": SCOPE}


def prompt(packet: dict[str, Any]) -> str:
    return """You are a safety-analysis copilot. Use only the supplied evidence. Do not claim ISO 26262 compliance, ASIL assignment, certification, root-cause proof, or autonomous approval. Return JSON only with keys risk_summary, evidence_used, recommended_mechanism_ids, next_verification_action, human_review_required, scope_statement. recommended_mechanism_ids must be selected only from allowed_mechanisms. human_review_required must be true.\n\nEVIDENCE:\n""" + json.dumps(packet, indent=2)


def call_ollama(prompt_text: str, model: str) -> dict[str, Any]:
    request = urllib.request.Request("http://127.0.0.1:11434/api/generate", data=json.dumps({"model": model, "prompt": prompt_text, "format": "json", "stream": False}).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response: return json.loads(json.loads(response.read())["response"])
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Ollama request failed: {exc}. Start Ollama and pull the selected model, or use --provider deterministic.") from exc


def call_openai(prompt_text: str, model: str) -> dict[str, Any]:
    if not os.getenv("OPENAI_API_KEY"): raise RuntimeError("OPENAI_API_KEY is not set. Keep it outside source control, then retry.")
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("OpenAI SDK is not installed. In the active environment run: pip install openai") from exc
    response = OpenAI().responses.create(model=model, instructions="Return only the required JSON object.", input=prompt_text)
    try: return json.loads(response.output_text)
    except json.JSONDecodeError as exc: raise RuntimeError("OpenAI response was not valid JSON; it was rejected.") from exc


def validate(draft: dict[str, Any], packet: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = {"risk_summary", "evidence_used", "recommended_mechanism_ids", "next_verification_action", "human_review_required", "scope_statement"}
    missing = required - set(draft)
    if missing: errors.append("missing keys: " + ", ".join(sorted(missing)))
    allowed = {item["id"] for item in packet["allowed_mechanisms"]}
    unsupported = set(draft.get("recommended_mechanism_ids", [])) - allowed
    if unsupported: errors.append("unsupported mechanism IDs: " + ", ".join(sorted(unsupported)))
    if draft.get("human_review_required") is not True: errors.append("human_review_required must be true")
    if draft.get("scope_statement") != SCOPE: errors.append("scope statement is missing or altered")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2]); parser.add_argument("--provider", choices=["deterministic", "ollama", "openai"], default="deterministic"); parser.add_argument("--model", default=None); parser.add_argument("--limit", type=int, default=5); parser.add_argument("--include-reserved", action="store_true"); parser.add_argument("--allow-fallback", action="store_true")
    args = parser.parse_args(); root = args.project.resolve()
    queue = pd.read_csv(root / "rtl_cad/results/final/prioritisation/safety_analysis_activity_queue.csv")
    if not args.include_reserved: queue = queue[queue["ml_evidence_state"] != "NOT_AVAILABLE_PENDING_MEASUREMENT"]
    queue = queue.head(args.limit)
    measured = pd.read_csv(root / "rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv")
    oof = pd.read_csv(root / "rtl_cad/results/final/ml/final_oof_predictions.csv")
    catalog = load_json(root / "rtl_cad/final_dissertation/safety_mechanism_taxonomy.json")
    outputs = []
    for row in queue.to_dict("records"):
        packet = evidence_packet(row, measured, oof, catalog); draft: dict[str, Any]
        if args.provider == "deterministic": draft = deterministic_draft(packet)
        else:
            try: draft = call_ollama(prompt(packet), args.model or "llama3.2") if args.provider == "ollama" else call_openai(prompt(packet), args.model or "gpt-5.5")
            except RuntimeError as exc:
                if not args.allow_fallback: raise
                draft = deterministic_draft(packet); draft["provider_fallback"] = str(exc)
        errors = validate(draft, packet)
        outputs.append({"status": "ACCEPTED_FOR_HUMAN_REVIEW" if not errors else "REJECTED_BY_GUARDRAIL", "provider": args.provider, "model": args.model, "evidence_packet": packet, "copilot_draft": draft, "validation_errors": errors})
    out = root / "rtl_cad/results/final/llm"; out.mkdir(parents=True, exist_ok=True)
    report = {"purpose": "Evidence-grounded LLM safety copilot. Numeric risk prediction remains the validated Random Forest workflow.", "provider": args.provider, "records": outputs, "scope": SCOPE}
    (out / "safety_copilot_report.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = ["# Safety Copilot Review Pack", "", SCOPE, ""]
    for item in outputs:
        packet, draft = item["evidence_packet"], item["copilot_draft"]
        lines += [f"## Rank {packet['analysis_rank']}: {packet['target']} / {packet['fault_type']}", f"Status: **{item['status']}**", f"Risk summary: {draft.get('risk_summary', 'Rejected output')}", f"Mechanisms: {', '.join(draft.get('recommended_mechanism_ids', [])) or 'None'}", f"Next action: {draft.get('next_verification_action', 'None')}", ""]
    (out / "safety_copilot_review_pack.md").write_text("\n".join(lines) + "\n")
    print(f"Wrote {len(outputs)} copilot records to {out}; provider={args.provider}.")


if __name__ == "__main__": main()
