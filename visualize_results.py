"""Create clear figures from measured campaign records, not from planned rows."""
from __future__ import annotations

import argparse
import os
import textwrap
from pathlib import Path
os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / "results" / ".matplotlib"))
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(); parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args(); root = args.project.resolve()
    data_path = root / "rtl_cad/dataset/processed/measured_fault_dataset.csv"
    if not data_path.exists():
        raise SystemExit("Measured dataset not found. Run ingest_measurements.py first.")
    data = pd.read_csv(data_path)
    output = root / "rtl_cad/results/figures"; output.mkdir(parents=True, exist_ok=True)
    recommendation_source = root / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv"
    candidate_count = len(pd.read_csv(recommendation_source)) if recommendation_source.exists() else 0
    plt.style.use("seaborn-v0_8-whitegrid")

    # End-to-end architecture: source inputs, executed stages, and retained outputs.
    fig, ax = plt.subplots(figsize=(13, 7.2))
    ax.set_xlim(0, 13); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("Executed RTL CAD ML safety-analysis architecture", fontsize=16, pad=16)
    def box(x, y, width, height, title, body, color):
        ax.add_patch(FancyBboxPatch(
            (x, y), width, height, boxstyle="round,pad=0.06,rounding_size=0.09",
            facecolor=color, edgecolor="#17365D", linewidth=1.25,
        ))
        ax.text(x + width / 2, y + height - 0.32, title, ha="center", va="top", fontsize=10, weight="bold")
        ax.text(x + width / 2, y + height / 2 - 0.18, body, ha="center", va="center", fontsize=8.2, linespacing=1.25)
    def arrow(x1, y1, x2, y2, label=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops={"arrowstyle": "->", "lw": 1.45, "color": "#495057"})
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + .18, label, ha="center", va="bottom", fontsize=7.2, color="#495057")

    # Inputs
    box(.35, 7.2, 2.25, 1.35, "RTL inputs", "Selected OpenTitan\nSystemVerilog subset\n19 module records", "#DCEEF8")
    box(.35, 4.75, 2.25, 1.35, "Campaign inputs", "Fault variant and\nseed-derived profile\ncontrolled testbench", "#FFF0C9")
    box(.35, 2.3, 2.25, 1.35, "Safety inputs", "Controlled safety\narchitecture and\nmechanism catalogue", "#F7D6DA")

    # Execution stages
    box(3.4, 7.2, 2.45, 1.35, "Static extraction", "RTL structural features\n+ direct-instantiation\nhierarchy topology", "#DCEEF8")
    box(3.4, 4.75, 2.45, 1.35, "Simulation campaign", "Verilator execution\n108 completed runs\nVCD and LCOV capture", "#FFF0C9")
    box(3.4, 2.3, 2.45, 1.35, "Propagation layer", "Alert/reset observables\n+ controlled path\nannotation", "#F7D6DA")
    box(6.6, 5.95, 2.45, 1.35, "Dataset assembly", "Merge measured labels\nwith pre-run RTL and\ngraph features", "#E5DDF7")
    box(6.6, 2.95, 2.45, 1.35, "ML and rules", "Random Forest baseline\ncoverage regression\ncandidate mechanisms", "#E5DDF7")

    # Outputs
    box(10.0, 7.2, 2.6, 1.35, "Structural outputs", "CSV/JSON features\nhierarchy graph\nselected RTL topology", "#D9F0E2")
    box(10.0, 4.75, 2.6, 1.35, "Measurement outputs", "Raw JSON, VCD, LCOV\nprocessed dataset\n108 propagation records", "#D9F0E2")
    box(10.0, 2.3, 2.6, 1.35, "Decision outputs", f"Metrics and predictions\n{candidate_count} candidate rules\nfigures and evidence manifest", "#D9F0E2")

    arrow(2.6, 7.88, 3.4, 7.88, "RTL files")
    arrow(2.6, 5.43, 3.4, 5.43, "fault config")
    arrow(2.6, 2.98, 3.4, 2.98, "architecture")
    arrow(5.85, 7.88, 10.0, 7.88, "features / hierarchy")
    arrow(5.85, 5.43, 6.6, 6.62, "measurements")
    arrow(5.85, 2.98, 6.6, 3.62, "paths")
    arrow(7.83, 5.95, 7.83, 4.3, "labelled dataset")
    arrow(9.05, 6.62, 10.0, 5.43, "dataset")
    arrow(9.05, 3.62, 10.0, 2.98, "ML results")
    ax.text(6.5, .6, "Scope: controlled research prototype. The safety graph is a harness mapping; the hierarchy is a selected-corpus lexical scan, not a full SoC netlist.", ha="center", fontsize=8.5)
    fig.tight_layout(); fig.savefig(output / "execution_architecture.png", dpi=180); plt.close(fig)

    # Presentation-oriented block diagram. It carries the same executed
    # interfaces as the detailed architecture figure but deliberately uses a
    # simpler left-to-right flow for report and viva readability.
    fig, ax = plt.subplots(figsize=(14, 8.2))
    ax.set_xlim(0, 14); ax.set_ylim(0, 10); ax.axis("off")
    ax.set_title("RTL CAD ML Safety Analysis  Executed Block Architecture", fontsize=18, weight="bold", pad=20)

    def block(x, y, w, h, title, body, face, edge="#17365D"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                                    facecolor=face, edgecolor=edge, linewidth=1.5))
        ax.text(x + w / 2, y + h - .28, title, ha="center", va="top", fontsize=10.2, weight="bold", color="#102A43")
        ax.text(x + w / 2, y + h / 2 - .16, body, ha="center", va="center", fontsize=8.5, linespacing=1.2, color="#1F2933")

    def link(x1, y1, x2, y2, label=None):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops={"arrowstyle": "->", "lw": 1.65, "color": "#486581"})
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + .14, label, fontsize=7.4, ha="center", color="#486581")

    # Source inputs
    block(.45, 7.15, 3.05, 1.4, "RTL reference input", "Selected OpenTitan SystemVerilog\n19 structural records", "#DCEEF8")
    block(5.48, 7.15, 3.05, 1.4, "Campaign input", "Target mapping, fault variant\nseed-derived physical profile", "#FFF0C9")
    block(10.50, 7.15, 3.05, 1.4, "Safety input", "Controlled safety architecture\nmechanism catalogue", "#F8D7DA")

    # Explicit file/data contract band
    block(.45, 5.30, 3.05, .85, "Structural interface", "RTL feature CSV  hierarchy JSON", "#EAF4FB")
    block(5.48, 5.30, 3.05, .85, "Measurement interface", "Raw JSON  VCD waveform  LCOV", "#FFF8E1")
    block(10.50, 5.30, 3.05, .85, "Safety interface", "Graph edges/features  rule catalogue", "#FCE8EA")
    link(1.97, 7.15, 1.97, 6.15, "source files")
    link(7.00, 7.15, 7.00, 6.15, "run configuration")
    link(12.02, 7.15, 12.02, 6.15, "semantics")

    # Executed pipeline
    stage_y, stage_w, stage_h = 3.20, 2.30, 1.25
    stage_x = [.30, 3.05, 5.80, 8.55, 11.30]
    stages = [
        ("1  Extract", "RTL structure and\ndirect hierarchy", "#DCEEF8"),
        ("2  Measure", "Verilator campaign\n108 completed runs", "#FFF0C9"),
        ("3  Annotate", "Alert/reset observables\ncontrolled paths", "#F8D7DA"),
        ("4  Assemble", "Pre-run features plus\nmeasured labels", "#E8DFF8"),
        ("5  Decide", "Random Forest baseline\ncandidate mechanisms", "#E8DFF8"),
    ]
    for x, (title, body, color) in zip(stage_x, stages):
        block(x, stage_y, stage_w, stage_h, title, body, color)
    for start, end in zip(stage_x[:-1], stage_x[1:]):
        link(start + stage_w, stage_y + stage_h / 2, end, stage_y + stage_h / 2)
    link(1.97, 5.30, 1.45, stage_y + stage_h)
    link(7.00, 5.30, 4.20, stage_y + stage_h)
    link(12.02, 5.30, 7.00, stage_y + stage_h)

    # Retained evidence/output layer
    block(.70, .88, 3.70, 1.25, "Structural evidence", "Feature CSV  hierarchy graph\n19 modules  10 direct edges", "#D9F0E2", "#2F855A")
    block(5.15, .88, 3.70, 1.25, "Measurement evidence", "108 JSON records  VCD traces\ncoverage and propagation records", "#D9F0E2", "#2F855A")
    block(9.60, .88, 3.70, 1.25, "Analysis evidence", f"Held-out metrics  predictions\n{candidate_count} candidate recommendations", "#D9F0E2", "#2F855A")
    link(1.45, stage_y, 2.55, 2.13)
    link(4.20, stage_y, 7.00, 2.13)
    link(12.45, stage_y, 11.45, 2.13)
    ax.text(7, .28, "Research scope: OpenTitan is an open-source reference corpus. Results are controlled-prototype evidence, not ISO 26262 certification or a full SoC netlist claim.", ha="center", fontsize=8.4, color="#495057")
    fig.tight_layout(); fig.savefig(output / "dissertation_execution_block_diagram.png", dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    counts = pd.crosstab(data["module"], data["fault_impact_class"])
    counts.reindex(columns=["low", "medium", "high"], fill_value=0).plot(kind="bar", stacked=True, ax=ax, color=["#8ecae6", "#ffb703", "#e63946"])
    ax.set_title("Measured fault impact outcomes by target")
    ax.set_xlabel("Target mapped to OpenTitan architecture")
    ax.set_ylabel("Number of completed Verilator experiments")
    ax.legend(title="Observed impact class")
    fig.tight_layout(); fig.savefig(output / "fault_impact_by_target.png", dpi=180); plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    order = list(data.groupby("fault_type")["line_coverage"].mean().sort_values().index)
    data.boxplot(column="line_coverage", by="fault_type", ax=ax, grid=False, rot=25)
    ax.set_title("Measured Verilator line coverage by fault type")
    ax.set_xlabel("Fault type")
    ax.set_ylabel("Line coverage percent")
    fig.suptitle(""); fig.tight_layout(); fig.savefig(output / "line_coverage_by_fault_type.png", dpi=180); plt.close(fig)

    # Seed sensitivity evidence. Seed itself is never an ML input; the plotted
    # variables are the deterministic physical fault profile derived before
    # simulation. This proves seeds produce distinct, reproducible instances.
    seed_output = root / "rtl_cad/results/seed_sensitivity"
    if {"injection_cycle", "fault_duration", "fault_magnitude", "bit_index", "alert_cycle", "reset_cycle"}.issubset(data.columns):
        focus = data[((data["module"] == "alert_handler") & (data["fault_type"] == "alert_pulse")) |
                     ((data["module"] == "sram_ctrl") & (data["fault_type"] == "data_bit_flip"))].copy()
        focus["alert_latency"] = focus["alert_cycle"] - focus["injection_cycle"]
        focus.loc[focus["alert_cycle"] < 0, "alert_latency"] = float("nan")
        focus["reset_latency"] = focus["reset_cycle"] - focus["injection_cycle"]
        focus.loc[focus["reset_cycle"] < 0, "reset_latency"] = float("nan")
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        for label, group in focus.groupby(["module", "fault_type"]):
            text = " / ".join(label).replace("_", " ")
            axes[0].plot(group["seed"], group["injection_cycle"], "o-", label=text + " injection")
            axes[0].plot(group["seed"], group["fault_duration"], "s--", label=text + " duration")
            axes[1].plot(group["seed"], group["alert_latency"], "o-", label=text + " alert latency")
            axes[1].plot(group["seed"], group["reset_latency"], "s--", label=text + " reset latency")
        axes[0].set(title="Seed derived fault profiles", xlabel="Reproducibility seed", ylabel="Cycle value")
        axes[1].set(title="Measured response timing", xlabel="Reproducibility seed", ylabel="Cycles after injection")
        for ax in axes:
            ax.grid(alpha=.25); ax.legend(fontsize=7)
        fig.suptitle("Seed sensitivity  physical profile and observed response", weight="bold")
        fig.text(.5, .01, "Seed is an identifier only. Injection cycle, duration, magnitude and bit index are pre-run physical profile inputs.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, .92)); fig.savefig(output / "seed_sensitivity_profile_response.png", dpi=180); plt.close(fig)

        selected = focus[focus["seed"].isin([1, 5])].sort_values(["module", "fault_type", "seed"])
        fig, ax = plt.subplots(figsize=(11.5, 4.8))
        rows = list(selected.to_dict("records"))
        labels = []
        for index, row in enumerate(rows):
            y = len(rows) - index
            labels.append(f"{row['module']} / {row['fault_type']} / seed {row['seed']}")
            ax.hlines(y, row["injection_cycle"], 32, color="#BCCCDC", linewidth=5, zorder=1)
            ax.vlines(row["injection_cycle"], y - .28, y + .28, color="#6A4C93", linewidth=3, label="Injection" if index == 0 else None)
            if row["alert_cycle"] >= 0:
                ax.scatter(row["alert_cycle"], y, color="#FFB703", s=75, zorder=3, label="Alert observed" if index == 0 else None)
            if row["reset_cycle"] >= 0:
                ax.scatter(row["reset_cycle"], y, color="#E63946", s=75, zorder=3, label="Reset or safe state observed" if index == 0 else None)
            ax.text(32.4, y, f"{row['fault_impact_class']}  duration {row['fault_duration']}  magnitude {row['fault_magnitude']}", va="center", fontsize=8)
        ax.set(yticks=range(1, len(rows) + 1), yticklabels=list(reversed(labels)), xlim=(0, 40), xlabel="Simulation cycle", title="Traceable seed 1 versus seed 5 fault timing")
        ax.grid(axis="x", alpha=.25); ax.legend(loc="lower left", fontsize=8)
        fig.text(.5, .01, "Each marker is calculated from a completed Verilator record; retained VCD files provide waveform-level traceability.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(output / "seed_1_vs_5_timeline.png", dpi=180); plt.close(fig)

    prediction_path = root / "rtl_cad/results/ml/held_out_predictions.csv"
    if prediction_path.exists():
        predictions = pd.read_csv(prediction_path)
        matrix = pd.crosstab(predictions["fault_impact_class"], predictions["predicted_fault_impact_class"], dropna=False)
        fig, ax = plt.subplots(figsize=(5, 4))
        image = ax.imshow(matrix.values, cmap="Blues")
        ax.set_xticks(range(len(matrix.columns)), matrix.columns); ax.set_yticks(range(len(matrix.index)), matrix.index)
        ax.set_xlabel("Predicted class"); ax.set_ylabel("Observed class"); ax.set_title("Held out module classification")
        for i in range(matrix.shape[0]):
            for j in range(matrix.shape[1]): ax.text(j, i, str(matrix.iloc[i, j]), ha="center", va="center")
        fig.colorbar(image, ax=ax, label="Experiments")
        fig.tight_layout(); fig.savefig(output / "held_out_confusion_matrix.png", dpi=180); plt.close(fig)

    graph_path = root / "rtl_cad/dataset/graph/safety_graph_edges.csv"
    if graph_path.exists():
        edges = pd.read_csv(graph_path)
        positions = {"aon_timer": (0, 1), "sram_ctrl": (0, -1), "alert_handler": (1.6, 0), "safe_state_controller": (3.2, 0)}
        fig, ax = plt.subplots(figsize=(8, 3.6))
        for node, (x, y) in positions.items():
            color = "#8ecae6" if node != "safe_state_controller" else "#ffb703"
            ax.scatter(x, y, s=3000, c=color, edgecolors="#17365D", zorder=2)
            ax.text(x, y, node.replace("_", "\n"), ha="center", va="center", fontsize=10, weight="bold", zorder=3)
        for edge in edges.to_dict("records"):
            sx, sy = positions[edge["source"]]; tx, ty = positions[edge["target"]]
            ax.annotate("", xy=(tx-.24, ty), xytext=(sx+.24, sy), arrowprops={"arrowstyle":"->", "color":"#17365D", "lw":2})
            ax.text((sx+tx)/2, (sy+ty)/2+.2, edge["relation"], ha="center", fontsize=9)
        ax.set_title("Controlled-harness safety architecture graph")
        ax.text(0.5, -0.18, "Research mapping only: not an extracted OpenTitan SoC netlist", transform=ax.transAxes, ha="center", fontsize=9)
        ax.set_xlim(-.7, 3.9); ax.set_ylim(-1.7, 1.7); ax.axis("off")
        fig.tight_layout(); fig.savefig(output / "controlled_safety_graph.png", dpi=180); plt.close(fig)

    hierarchy_path = root / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy_edges.csv"
    hierarchy_nodes_path = root / "rtl_cad/dataset/hierarchy/rtl_module_hierarchy_features.csv"
    if hierarchy_path.exists() and hierarchy_nodes_path.exists():
        hierarchy_edges = pd.read_csv(hierarchy_path)
        hierarchy_nodes = pd.read_csv(hierarchy_nodes_path)
        children = {node: [] for node in hierarchy_nodes["module"]}
        incoming = {node: [] for node in hierarchy_nodes["module"]}
        for edge in hierarchy_edges.to_dict("records"):
            children[edge["source_module"]].append(edge["target_module"])
            incoming[edge["target_module"]].append(edge["source_module"])
        levels = {node: 0 for node, parents in incoming.items() if not parents}
        pending = set(children) - set(levels)
        while pending:
            progressed = False
            for node in sorted(pending):
                if all(parent in levels for parent in incoming[node]):
                    levels[node] = 1 + max([levels[parent] for parent in incoming[node]], default=-1)
                    progressed = True
            if not progressed:
                for node in sorted(pending): levels[node] = 0
                break
            pending -= set(levels)
        # A grouped layout remains legible for the selected 19-module corpus:
        # connected OpenTitan IP fragments are shown as hierarchy columns and
        # standalone package/register definitions are explicitly separated.
        positions = {}
        y_offsets = {"alert_handler": 7.0, "aon_timer": -0.5, "sram_ctrl": -4.0}
        for target, y0 in y_offsets.items():
            members = hierarchy_nodes[hierarchy_nodes["target"] == target]["module"].tolist()
            roots = sorted(node for node in members if not incoming[node])
            connected_roots = [node for node in roots if children[node]]
            for index, root_node in enumerate(connected_roots):
                positions[root_node] = (0, y0 - index * 0.9)
            children_nodes = sorted(node for node in members if incoming[node] and levels[node] == 1)
            for index, node in enumerate(children_nodes):
                positions[node] = (4.5, y0 + 3.1 - index * 1.25)
            grandchildren = sorted(node for node in members if incoming[node] and levels[node] >= 2)
            for index, node in enumerate(grandchildren):
                positions[node] = (9.0, y0 - 1.8 - index * 1.25)
        standalone = sorted(node for node in hierarchy_nodes["module"] if node not in positions)
        for index, node in enumerate(standalone):
            positions[node] = (9.0, -6.2 - index * 1.2)
        colors = {"aon_timer": "#8ecae6", "sram_ctrl": "#ffb703", "alert_handler": "#e63946"}
        fig, ax = plt.subplots(figsize=(12, 10))
        for edge in hierarchy_edges.to_dict("records"):
            sx, sy = positions[edge["source_module"]]; tx, ty = positions[edge["target_module"]]
            ax.annotate("", xy=(tx - .35, ty), xytext=(sx + .55, sy), arrowprops={"arrowstyle": "->", "color": "#6c757d", "lw": 1.2})
        for row in hierarchy_nodes.to_dict("records"):
            x, y = positions[row["module"]]
            ax.text(
                x, y, textwrap.fill(row["module"].replace("_", " "), width=15),
                ha="center", va="center", fontsize=8, zorder=3,
                bbox={"boxstyle": "round,pad=0.42", "facecolor": colors.get(row["target"], "#adb5bd"), "edgecolor": "#17365D"},
            )
        ax.set_title("Selected OpenTitan RTL direct-instantiation hierarchy")
        ax.text(0, 11.6, "alert_handler fragment", color="#b42330", weight="bold")
        ax.text(0, 1.5, "aon_timer fragment", color="#176b90", weight="bold")
        ax.text(0, -2.2, "sram_ctrl fragment", color="#a36500", weight="bold")
        ax.text(8.0, -5.0, "Standalone selected\ndefinitions", color="#555555", weight="bold", ha="center")
        ax.text(0.5, -0.04, "Static lexical extraction from the selected RTL corpus; not an elaborated full-SoC netlist", transform=ax.transAxes, ha="center", fontsize=9)
        ax.set_xlim(-1.5, 11.5); ax.set_ylim(-10.5, 12.3); ax.axis("off")
        fig.tight_layout(); fig.savefig(output / "selected_rtl_hierarchy.png", dpi=180); plt.close(fig)

    recommendation_path = root / "rtl_cad/results/recommendations/safety_mechanism_recommendations.csv"
    if recommendation_path.exists():
        recommendations = pd.read_csv(recommendation_path)
        fig, ax = plt.subplots(figsize=(8, 4.5))
        recommendations["mechanism_id"].value_counts().sort_values().plot(kind="barh", ax=ax, color="#2E75B6")
        ax.set_title("Candidate safety-mechanism recommendations by rule")
        ax.set_xlabel("Recommendation records")
        ax.set_ylabel("Candidate mechanism")
        fig.tight_layout(); fig.savefig(output / "candidate_safety_mechanisms.png", dpi=180); plt.close(fig)

    # Compact evidence dashboard: every value is aggregated from completed
    # Verilator records. It helps a viva audience connect the campaign inputs
    # to coverage and safety-observability outcomes at a glance.
    profile = data.groupby("module", as_index=False).agg(
        completed_runs=("experiment_id", "size"),
        mean_line_coverage=("line_coverage", "mean"),
        safe_state_observed_rate=("reaches_safe_state", "mean"),
    ).sort_values("module")
    labels = profile["module"].str.replace("_", "\n", regex=False)
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.1))
    palette = ["#2E75B6", "#FFB703", "#E63946"]
    axes[0].bar(labels, profile["completed_runs"], color=palette)
    axes[0].set_title("Completed experiments"); axes[0].set_ylabel("Runs")
    axes[1].bar(labels, profile["mean_line_coverage"], color=palette)
    axes[1].set_title("Mean measured line coverage"); axes[1].set_ylabel("Percent")
    axes[1].set_ylim(0, 100)
    axes[2].bar(labels, 100 * profile["safe_state_observed_rate"], color=palette)
    axes[2].set_title("Safe-state observable rate"); axes[2].set_ylabel("Percent")
    axes[2].set_ylim(0, 105)
    for ax in axes:
        ax.tick_params(axis="x", labelsize=9)
        ax.grid(axis="y", alpha=.25)
    fig.suptitle("Measured campaign evidence dashboard", fontsize=14, weight="bold")
    fig.text(.5, .01, "Completed controlled-harness Verilator records; a safe-state observable is not an ISO 26262 metric.", ha="center", fontsize=8.5)
    fig.tight_layout(rect=(0, .06, 1, .92)); fig.savefig(output / "measured_campaign_dashboard.png", dpi=180); plt.close(fig)

    # Propagation view: shows the measured observable chain from a source IP
    # through the controlled architecture to the safe-state controller.
    propagation_path = root / "rtl_cad/dataset/propagation/measured_propagation_events.csv"
    if propagation_path.exists():
        propagation = pd.read_csv(propagation_path)
        propagation["reaches_safe_state"] = propagation["reaches_safe_state"].astype(float)
        propagation_summary = propagation.groupby("source_node", as_index=False).agg(
            records=("experiment_id", "size"),
            mean_measured_depth=("measured_propagation_depth", "mean"),
            safe_state_rate=("reaches_safe_state", "mean"),
        ).sort_values("source_node")
        fig, ax1 = plt.subplots(figsize=(9, 4.6))
        y = range(len(propagation_summary))
        bars = ax1.barh(y, propagation_summary["mean_measured_depth"], color="#6A4C93", label="Measured propagation depth")
        ax1.set_yticks(list(y), propagation_summary["source_node"].str.replace("_", " ", regex=False))
        ax1.set_xlabel("Mean measured propagation depth")
        ax1.set_title("Failure-propagation observability in the controlled safety graph")
        ax2 = ax1.twiny()
        ax2.plot(100 * propagation_summary["safe_state_rate"], y, "o-", color="#E63946", lw=2, label="Safe-state observable rate")
        ax2.set_xlabel("Safe-state observable rate (%)", color="#E63946")
        ax2.set_xlim(0, 105)
        ax1.set_xlim(0, max(2.18, propagation_summary["mean_measured_depth"].max() + .22))
        for bar, count in zip(bars, propagation_summary["records"]):
            ax1.text(bar.get_width() + .04, bar.get_y() + bar.get_height()/2, f"n={count}", va="center", fontsize=9)
        ax1.grid(axis="x", alpha=.25)
        fig.text(.5, .01, "Path annotations are controlled-harness mappings, not extracted full-SoC signal paths.", ha="center", fontsize=8.5)
        fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(output / "propagation_observability_profile.png", dpi=180); plt.close(fig)

    # Held-out coverage regression is shown separately from the classification
    # matrix so the ML contribution is auditable in two distinct tasks.
    if prediction_path.exists():
        predictions = pd.read_csv(prediction_path)
        required = {"observed_line_coverage", "predicted_line_coverage"}
        if required.issubset(predictions.columns):
            observed = predictions["observed_line_coverage"]
            predicted = predictions["predicted_line_coverage"]
            low = min(observed.min(), predicted.min()) - 2
            high = max(observed.max(), predicted.max()) + 2
            fig, ax = plt.subplots(figsize=(6.4, 5.2))
            for module, group in predictions.groupby("module"):
                ax.scatter(group["observed_line_coverage"], group["predicted_line_coverage"], s=54, alpha=.78, label=module.replace("_", " "))
            ax.plot([low, high], [low, high], "--", color="#495057", label="Ideal prediction")
            mae = (observed - predicted).abs().mean()
            ax.text(.04, .94, f"Held-out MAE = {mae:.2f} percentage points\n36 held-out experiments (one module group)", transform=ax.transAxes,
                    va="top", bbox={"boxstyle":"round,pad=.35", "facecolor":"#FFF3CD", "edgecolor":"#C9A227"})
            ax.set(xlim=(low, high), ylim=(low, high), xlabel="Observed Verilator line coverage (%)", ylabel="Random Forest prediction (%)",
                   title="Held-out ML coverage-regression validation")
            ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=.25)
            fig.text(.5, .01, "Group-held-out evaluation; controlled research dataset only, not a certification-performance claim.", ha="center", fontsize=8.2)
            fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(output / "held_out_coverage_regression.png", dpi=180); plt.close(fig)

    # Enhancement 1: propagation priority is computed from measured alert,
    # reset, safe-state and toggle observability—not inferred RTL behaviour.
    enhanced_propagation_path = root / "rtl_cad/results/propagation/propagation_observability_summary.csv"
    if enhanced_propagation_path.exists():
        enhanced = pd.read_csv(enhanced_propagation_path).sort_values("propagation_observability_priority")
        labels = (enhanced["source_node"] + " / " + enhanced["fault_type"]).str.replace("_", " ", regex=False)
        fig, ax = plt.subplots(figsize=(10, 5.4))
        colours = ["#E63946" if value >= 80 else "#FFB703" if value >= 40 else "#5DADE2" for value in enhanced["propagation_observability_priority"]]
        ax.barh(labels, enhanced["propagation_observability_priority"], color=colours)
        ax.set(xlim=(0, 105), xlabel="Propagation observability priority (0–100)", title="Measured failure-propagation observability priority")
        ax.grid(axis="x", alpha=.25)
        ax.text(.99, .02, "Priority = safe-state, reset, alert and toggle observability; research triage only.", transform=ax.transAxes, ha="right", va="bottom", fontsize=8)
        fig.tight_layout(); fig.savefig(output / "propagation_observability_priority.png", dpi=180); plt.close(fig)

    # Enhancement 2: algorithms share the exact same module-held-out split.
    # Keeping classifier and regressor panels separate makes their metrics
    # auditable and avoids comparing incomparable quantities.
    comparison_path = root / "rtl_cad/results/ml_comparison/model_comparison.csv"
    if comparison_path.exists():
        comparison = pd.read_csv(comparison_path)
        classification = comparison[comparison["task"] == "fault_impact_classification"].copy()
        regression = comparison[comparison["task"] == "coverage_regression"].copy()
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        axes[0].bar(classification["model"], classification["macro_f1"], color=["#A0AEC0", "#63B3ED", "#2F855A"])
        axes[0].set(title="Held-out fault-impact classification", ylabel="Macro F1", ylim=(0, 1.08))
        axes[0].tick_params(axis="x", rotation=18)
        for bar, value in zip(axes[0].patches, classification["macro_f1"]): axes[0].text(bar.get_x()+bar.get_width()/2, value+.03, f"{value:.2f}", ha="center")
        axes[1].bar(regression["model"], regression["mae_pp"], color=["#A0AEC0", "#F6AD55", "#2F855A"])
        axes[1].set(title="Held-out line-coverage regression", ylabel="MAE (percentage points)")
        axes[1].tick_params(axis="x", rotation=18)
        for bar, value in zip(axes[1].patches, regression["mae_pp"]): axes[1].text(bar.get_x()+bar.get_width()/2, value+max(regression["mae_pp"])*.025, f"{value:.2f}", ha="center")
        fig.suptitle("ML baseline comparison under one module-held-out split", weight="bold")
        fig.text(.5, .01, "Small controlled benchmark: use to compare methods, not to claim production generalisation or ISO 26262 performance.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, .92)); fig.savefig(output / "ml_model_comparison.png", dpi=180); plt.close(fig)

    # Dissertation ML validation: all three RTL modules are held out in turn.
    # Plot distributions rather than only one favourable held-out split.
    validation_path = root / "rtl_cad/results/ml_validation/leave_one_module_out_metrics.csv"
    ablation_path = root / "rtl_cad/results/ml_validation/feature_ablation_metrics.csv"
    importance_path = root / "rtl_cad/results/ml_validation/rf_feature_importance.csv"
    safety_matrix_path = root / "rtl_cad/results/safety_case/safety_analysis_evidence_matrix.csv"
    if validation_path.exists():
        validation = pd.read_csv(validation_path)
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        cls = validation[validation["task"] == "fault_impact_classification"]
        reg = validation[validation["task"] == "coverage_regression"]
        for model, group in cls.groupby("model", sort=False):
            axes[0].plot(group["held_out_module"], group["macro_f1"], "o-", label=model.replace("-", " "))
        axes[0].set(title="Leave-one-module-out classification", ylabel="Macro F1", ylim=(0, 1.08), xlabel="Held-out RTL module")
        axes[0].legend(fontsize=8); axes[0].grid(alpha=.25)
        for model, group in reg.groupby("model", sort=False):
            axes[1].plot(group["held_out_module"], group["mae_pp"], "o-", label=model.replace("-", " "))
        axes[1].set(title="Leave-one-module-out coverage regression", ylabel="MAE (percentage points)", xlabel="Held-out RTL module")
        axes[1].legend(fontsize=8); axes[1].grid(alpha=.25)
        fig.suptitle("Cross-module ML validation: every RTL target held out once", weight="bold")
        fig.text(.5, .01, "Three-module controlled benchmark; fold variation is reported rather than hidden.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, .92)); fig.savefig(output / "leave_one_module_out_validation.png", dpi=180); plt.close(fig)
    if ablation_path.exists():
        ablation = pd.read_csv(ablation_path)
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
        cls = ablation[ablation["task"] == "fault_impact_classification"].groupby("feature_set", as_index=False)["macro_f1"].mean()
        reg = ablation[ablation["task"] == "coverage_regression"].groupby("feature_set", as_index=False)["mae_pp"].mean()
        labels = cls["feature_set"].str.replace("-", " ", regex=False)
        axes[0].bar(labels, cls["macro_f1"], color="#2F855A"); axes[0].set(title="RF classification feature ablation", ylabel="Mean Macro F1", ylim=(0, 1.08)); axes[0].tick_params(axis="x", rotation=18)
        labels = reg["feature_set"].str.replace("-", " ", regex=False)
        axes[1].bar(labels, reg["mae_pp"], color="#2E75B6"); axes[1].set(title="RF coverage feature ablation", ylabel="Mean MAE (percentage points)"); axes[1].tick_params(axis="x", rotation=18)
        fig.suptitle("Does static RTL and topology add value beyond the physical fault profile?", weight="bold")
        fig.text(.5, .01, "If bars are equal, do not claim graph features improve classification on this controlled dataset.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, .92)); fig.savefig(output / "rf_feature_ablation.png", dpi=180); plt.close(fig)
    if importance_path.exists():
        importance = pd.read_csv(importance_path).head(10).sort_values("mean_importance")
        fig, ax = plt.subplots(figsize=(9, 5.2))
        ax.barh(importance["feature"].str.replace("_", " ", regex=False), importance["mean_importance"], color="#6A4C93")
        ax.set(title="Random Forest feature importance across held-out folds", xlabel="Mean impurity importance")
        ax.grid(axis="x", alpha=.25)
        fig.text(.5, .01, "Exploratory importance only; correlated features and small data require cautious interpretation.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(output / "rf_feature_importance.png", dpi=180); plt.close(fig)
    if safety_matrix_path.exists():
        evidence = pd.read_csv(safety_matrix_path).sort_values("propagation_observability_priority", ascending=False)
        columns = ["observed_high_rate", "oof_predicted_high_rate", "safe_state_observed_rate", "propagation_observability_priority"]
        matrix = evidence[columns].copy(); matrix["propagation_observability_priority"] /= 100
        labels = (evidence["source_node"] + " / " + evidence["fault_type"]).str.replace("_", " ", regex=False)
        fig, ax = plt.subplots(figsize=(9.6, 5.8))
        image = ax.imshow(matrix.values, cmap="YlOrRd", vmin=0, vmax=1, aspect="auto")
        ax.set_xticks(range(len(columns)), ["Observed\nhigh impact", "OOF predicted\nhigh impact", "Safe-state\nobserved", "Propagation\npriority"])
        ax.set_yticks(range(len(labels)), labels)
        for row in range(matrix.shape[0]):
            for col in range(matrix.shape[1]): ax.text(col, row, f"{matrix.iloc[row, col]:.2f}", ha="center", va="center", fontsize=8)
        fig.colorbar(image, ax=ax, label="Normalised evidence value")
        ax.set_title("Safety-analysis evidence matrix: ML prediction + measured propagation")
        fig.text(.5, .01, "OOF = prediction for an RTL module never seen in training; mechanisms remain separately rule-based candidates.", ha="center", fontsize=8.2)
        fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(output / "safety_analysis_evidence_matrix.png", dpi=180); plt.close(fig)
    print(f"Wrote figures to {output}")


if __name__ == "__main__": main()
