"""Generate reproducible, non-proprietary synthetic automotive SoC data."""

from __future__ import annotations

import json
import random
from pathlib import Path


NODE_TYPES = [
    "CPU", "GPU", "Memory", "Cache", "Bus", "DMA", "Watchdog", "Timer",
    "CAN_Controller", "Ethernet_MAC", "Sensor_Interface", "Power_Management",
]
ASIL_LEVELS = ["A", "B", "C", "D"]
ASIL_WEIGHTS = [0.40, 0.30, 0.20, 0.10]
FAILURE_MODES = [
    "stuck_at", "data_corruption", "timing_violation", "loss_of_function",
    "communication_error", "transient_fault", "power_fault",
]


def mechanism_for(node_type: str, failure_modes: list[str], asil: str) -> tuple[str, str]:
    """Return a transparent synthetic label and the rule used to make it."""
    # Type-led rules keep each synthetic class sufficiently represented for a
    # reproducible baseline while retaining domain-inspired label rationale.
    if node_type == "CPU":
        return "Lockstep", "Processor redundancy rule"
    if node_type in {"Memory", "Cache"}:
        return "ECC", "Memory or data-corruption rule"
    if node_type in {"Bus", "CAN_Controller", "Ethernet_MAC"}:
        return "CRC", "Communication-integrity rule"
    if node_type in {"Watchdog", "Timer"}:
        return "Watchdog", "Timing-supervision rule"
    if node_type == "Power_Management":
        return "Voltage_Monitor", "Power-monitoring rule"
    if "data_corruption" in failure_modes:
        return "ECC", "Data-corruption rule"
    if "communication_error" in failure_modes:
        return "CRC", "Communication-integrity rule"
    if "timing_violation" in failure_modes:
        return "Watchdog", "Timing-supervision rule"
    if "power_fault" in failure_modes:
        return "Voltage_Monitor", "Power-monitoring rule"
    return "Parity", "Default integrity-check rule"


def generate_soc_data(node_count: int = 300, seed: int = 42) -> dict:
    if node_count < 20:
        raise ValueError("Use at least 20 nodes so every class is represented.")

    rng = random.Random(seed)
    nodes = []
    for index in range(node_count):
        node_type = NODE_TYPES[index % len(NODE_TYPES)]
        asil = rng.choices(ASIL_LEVELS, weights=ASIL_WEIGHTS, k=1)[0]
        modes = rng.sample(FAILURE_MODES, k=rng.randint(1, 3))
        mechanism, rationale = mechanism_for(node_type, modes, asil)
        nodes.append(
            {
                "id": f"{node_type}_{index:03d}",
                "type": node_type,
                "asil": asil,
                "failure_modes": modes,
                "safety_mechanisms": [mechanism],
                "primary_mechanism": mechanism,
                "label_rationale": rationale,
                "diagnostic_coverage": round(rng.uniform(0.60, 0.99), 3),
            }
        )

    edges = []
    edge_types = ["data_path", "control_path", "dependency"]
    # Every node after the first has an upstream dependency, so the graph is connected.
    for index in range(1, node_count):
        parent = rng.randrange(max(0, index - 12), index)
        edges.append(
            {
                "source": nodes[parent]["id"],
                "target": nodes[index]["id"],
                "type": rng.choice(edge_types),
                "weight": round(rng.uniform(0.5, 1.0), 2),
            }
        )
        if index > 5 and rng.random() < 0.35:
            extra_parent = rng.randrange(0, index)
            edges.append(
                {
                    "source": nodes[extra_parent]["id"],
                    "target": nodes[index]["id"],
                    "type": rng.choice(edge_types),
                    "weight": round(rng.uniform(0.5, 1.0), 2),
                }
            )
    return {"nodes": nodes, "edges": edges, "metadata": {"synthetic": True, "seed": seed}}


def write_synthetic_data(output_path: str | Path, node_count: int = 300, seed: int = 42) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(generate_soc_data(node_count, seed), indent=2), encoding="utf-8")
    return output
