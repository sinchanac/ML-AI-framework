"""Generate self-contained PNG evidence for the dissertation workflow."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

# Keep Matplotlib state within the project instead of the user's protected home.
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / "results/.matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.patches import FancyBboxPatch


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); project = args.project.resolve()
    figures = project / "rtl_cad/results/final/figures"; figures.mkdir(parents=True, exist_ok=True)
    architecture = json.loads((project / "rtl_cad/final_dissertation/soc_safety_architecture.json").read_text())
    graph = nx.DiGraph(); graph.add_nodes_from((node["id"], node) for node in architecture["nodes"]); graph.add_edges_from((edge["source"], edge["target"], edge) for edge in architecture["edges"])
    # Fixed layered placement communicates the intended unit → monitor → safe-state direction.
    pos = {"ibex_cs_registers": (0.15, 0.77), "ibex_load_store_unit": (0.15, 0.57), "ibex_alu": (0.15, 0.37), "aon_timer": (0.15, 0.02), "sram_ctrl": (0.15, -0.14), "ibex_fault_monitor": (0.48, 0.57), "alert_handler": (0.69, 0.45), "safe_state_controller": (0.91, 0.45)}
    labels = {"ibex_cs_registers": "Ibex CSR /\nexception control\n(measured)", "ibex_load_store_unit": "Ibex load-store\nunit (measured)", "ibex_alu": "Ibex ALU\n(measured)", "aon_timer": "AON timer", "sram_ctrl": "SRAM control", "ibex_fault_monitor": "CPU fault\nmonitor", "alert_handler": "Alert\nhandler", "safe_state_controller": "Controlled\nsafe state"}
    fig, ax = plt.subplots(figsize=(13.5, 7.8))
    regions = [(0.02, 0.29, 0.29, 0.63, "CPU unit fault sources"), (0.02, -0.22, 0.29, 0.42, "Safety-IP fault sources"), (0.36, 0.20, 0.22, 0.57, "Detection boundary"), (0.59, 0.20, 0.19, 0.57, "Safety aggregation"), (0.81, 0.20, 0.16, 0.57, "Reaction endpoint")]
    for x, y, w, h, label in regions:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.015", linewidth=1.2, edgecolor="#C9D5DF", facecolor="#F4F7FA", zorder=0))
        ax.text(x + w / 2, y + h + 0.025, label, ha="center", va="bottom", color="#17365D", fontsize=9, fontweight="bold")
    nx.draw_networkx_edges(graph.subgraph(pos), pos, arrows=True, arrowstyle="-|>", arrowsize=20, width=2.5, edge_color="#536878", ax=ax)
    for node in pos:
        colour = "#2B6F9C" if graph.nodes[node]["kind"] == "rtl_target" else "#D9822B"
        ax.scatter(*pos[node], s=3000, color=colour, edgecolors="white", linewidths=2.0, zorder=3)
        ax.text(*pos[node], labels[node], ha="center", va="center", fontsize=8.0, color="white", fontweight="bold", zorder=4)
    ax.set_title("Declared bottom-up controlled safety graph", fontweight="bold", fontsize=18); ax.text(.5, -.10, architecture["scope"], transform=ax.transAxes, ha="center", fontsize=8.5, wrap=True); ax.set_xlim(-.03, 1.02); ax.set_ylim(-.27, 1.02); ax.axis("off"); fig.tight_layout(); fig.savefig(figures / "bottom_up_safety_architecture.png", dpi=180); plt.close(fig)
    queue = pd.read_csv(project / "rtl_cad/results/final/prioritisation/safety_analysis_activity_queue.csv")
    labels = queue["target"] + " / " + queue["fault_type"]
    state_colours = {"MEASURED_EXISTING": "#2B6F9C", "IBEX_ALU_VERILATOR_EXECUTION": "#287C72", "IBEX_LSU_VERILATOR_EXECUTION": "#4A9B45", "IBEX_CSR_VERILATOR_EXECUTION": "#7654A6", "PLANNED_IBEX": "#D9822B"}
    colours = [state_colours[state] for state in queue["campaign_state"]]
    fig, ax = plt.subplots(figsize=(13, 8)); ax.barh(labels[::-1], queue["evidence_enriched_priority_score"].iloc[::-1], color=colours[::-1]); ax.set_xlim(0, 1.05); ax.set_xlabel("Prioritisation score"); ax.set_title("AI-assisted safety-analysis activity queue", fontweight="bold"); ax.grid(axis="x", alpha=.25); ax.text(.01, -.16, "Blue: measured safety-IP OOF evidence. Teal: measured Ibex ALU OOF. Green: measured Ibex LSU OOF. Purple: measured Ibex CSR OOF.", transform=ax.transAxes, fontsize=9); fig.tight_layout(); fig.savefig(figures / "ai_safety_analysis_priority_queue.png", dpi=180); plt.close(fig)
    plan = pd.read_csv(project / "rtl_cad/dataset/final/plans/final_campaign_plan.csv")
    counts = plan.groupby(["design_family", "campaign_state"], as_index=False).size()
    bar_colours = [state_colours[state] for state in counts["campaign_state"]]
    state_labels = {"MEASURED_EXISTING": "Safety IP\nmeasured", "IBEX_ALU_VERILATOR_EXECUTION": "Ibex ALU\nmeasured", "IBEX_LSU_VERILATOR_EXECUTION": "Ibex LSU\nmeasured", "IBEX_CSR_VERILATOR_EXECUTION": "Ibex CSR\nmeasured", "PLANNED_IBEX": "Ibex\nreserved"}
    fig, ax = plt.subplots(figsize=(10, 5.6)); ax.bar([state_labels[state] for state in counts["campaign_state"]], counts["size"], color=bar_colours); ax.set_ylabel("Controlled experiments"); ax.set_title("Cross-design campaign composition", fontweight="bold"); ax.bar_label(ax.containers[0]); ax.grid(axis="y", alpha=.25); ax.text(.5, -.14, "Blue/teal/green/purple: completed measured campaigns. All rows shown enter the controlled evidence workflow.", transform=ax.transAxes, ha="center", fontsize=8.7); fig.tight_layout(); fig.savefig(figures / "cross_design_campaign_composition.png", dpi=180); plt.close(fig)
    print(f"Wrote final dissertation figures to {figures}")


if __name__ == "__main__":
    main()
