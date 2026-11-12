"""Create a detailed, editable WILP-format M.Tech dissertation report.

This builder expands the short report into a documentation-grade evidence
record. Every technical claim is bounded to the measured controlled prototype.
"""
from __future__ import annotations

import sys
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_final_dissertation_report as b

ROOT = b.ROOT
FINAL = b.FINAL
OUT = HERE / "Detailed_Final_Dissertation_Report.docx"
ASSETS = HERE / "_final_report_assets"


def topic(doc, title, paragraphs, table=None, figure=None):
    """A documentation topic that flows naturally with adjacent material."""
    b.heading(doc, title, 2)
    for text in paragraphs:
        b.p(doc, text)
    if table:
        headers, rows, widths, caption = table
        b.add_table(doc, headers, rows, widths, 8.5)
        b.caption(doc, caption)
    if figure:
        path, cap, width = figure
        b.figure(doc, path, cap, width)


def bullet(doc, items):
    for item in items:
        b.p(doc, "• " + item)


def compact_front_matter(doc, start_index, line_spacing=1.15):
    """Keep formal front-matter blocks on their intended single pages."""
    for para in doc.paragraphs[start_index:]:
        para.paragraph_format.line_spacing = line_spacing
        para.paragraph_format.space_after = b.Pt(2)


def add_extended_contents(doc):
    b.heading(doc, "Table of Contents", 1)
    rows = [
        ["1", "Introduction, motivation and research contribution"],
        ["2", "Functional safety, RTL analysis and AI background"],
        ["3", "Research problem, requirements and scope boundary"],
        ["4", "Integrated framework architecture and interfaces"],
        ["5", "Open-source RTL corpus and module-level study"],
        ["6", "Execution structure, scripts, files and reproducibility"],
        ["7", "Graph-based safety analysis and propagation model"],
        ["8", "Machine-learning implementation and validation"],
        ["9", "AI safety copilot integration and guardrails"],
        ["10", "Measured results, interpretation and discussion"],
        ["11", "Conclusions, limitations and final extension plan"],
        ["References", "Standards, repositories, tools and publications"],
        ["Appendices", "Live-viva commands, file inventory and test cases"],
    ]
    b.add_table(doc, ["Chapter", "Contents"], rows, [1.15, 5.85], 9)
    b.heading(doc, "List of Figures", 1)
    rows = [
        ["4.1", "Controlled bottom-up safety architecture"], ["4.2", "Evidence-grounded AI and ML workflow"],
        ["5.1", "Cross-design campaign composition"], ["6.1", "Execution evidence lineage"], ["6.2", "Final corpus seed sensitivity"], ["6.3", "Representative seed timing"],
        ["7.1", "Controlled propagation graph interpretation"], ["7.2", "Fault-response matrix"], ["8.1", "Machine-learning feature-to-decision flow"], ["8.2", "Cross-module LOMO model comparison"], ["8.3", "Out-of-fold classification diagnostic"], ["8.4", "Out-of-fold coverage diagnostic"],
        ["9.1", "Bounded AI copilot control loop"], ["10.1", "Safety-analysis activity priority queue"], ["10.2", "Prioritisation evaluation curves"],
        ["10.3", "Final KPI dashboard"],
    ]
    b.add_table(doc, ["Figure", "Title"], rows, [1.0, 6.0], 9)
    b.heading(doc, "List of Tables", 1)
    rows = [["3.1", "Research objectives and measurable evidence"], ["4.1", "Layer interfaces"], ["5.1", "Selected RTL target roles"], ["6.1", "Script-by-script execution map"], ["7.1", "Propagation graph feature semantics"], ["8.1", "Feature groups and ML role"], ["10.1", "Held-out ML metrics"], ["10.2", "Ranking-method comparison"], ["A.1", "Evidence-file inventory"]]
    b.add_table(doc, ["Table", "Title"], rows, [1.0, 6.0], 9)
    b.page_break(doc)


def make_diagrams():
    # Reuse the report's native deterministic diagram generator.
    ASSETS.mkdir(exist_ok=True)
    ml = ASSETS / "ml_evidence_workflow.png"
    b.make_ml_architecture(ml)
    return ml


def chapter1(doc):
    b.heading(doc, "1 Introduction Motivation and Research Contribution", 1)
    b.p(doc, "This detailed dissertation report records the implementation and analysis of an evidence-grounded workflow for RTL safety research. The work begins with selected open-source RTL modules, executes reproducible controlled fault scenarios, records simulation evidence, associates the observations with a declared propagation graph, and applies machine learning to rank analysis activities. It uses functional-safety language to frame the research problem, while maintaining a clear boundary from a production safety case or ISO 26262 certification argument.")
    b.p(doc, "The report is designed to answer two complementary needs. First, it gives a university examiner a traceable explanation from script to output file to result. Second, it establishes an honest technical baseline for a later, larger research evaluation involving balanced controls, independent RTL families and graph-neural-network comparison.")
    b.page_break(doc)
    topic(doc, "1.1 Why RTL safety analysis needs prioritisation", [
        "Automotive SoCs contain many interacting blocks and an enormous state space. A safety engineer cannot treat every potential fault scenario with identical urgency. An analysis workflow therefore needs a transparent way to decide which simulations, waveforms and review items should be inspected first.",
        "The proposed prioritisation does not replace hazard analysis, safety goals, ASIL allocation, FMEDA or verification planning. It is an engineering-support layer that turns existing RTL evidence into a review order. This distinction is central to both the methodology and the claims in this report.",
        "The project uses six selected targets to represent timing, memory-integrity, safety-aggregation, datapath, memory-access and control-path functions. Together they create a deliberately small but heterogeneous research corpus in which the effect of module role, source complexity, graph position and observed response can be examined."
    ])
    topic(doc, "1.2 Dissertation contribution", [
        "The primary contribution is an integrated evidence chain, rather than an isolated model or a decorative dashboard. One completed run has a deterministic identity, injection settings, a simulation record, waveform location, coverage location, measured observations, derived impact label, graph annotation and downstream ranking contribution.",
        "The implementation contributes a common dataset schema across two open-source RTL design families. It also preserves an explicit distinction between measured attributes and derived annotations. For example, alert_seen is a controlled-harness observation, whereas fault_impact_class is a transparent rule-derived research label.",
        "A second contribution is the leave-one-module-out validation protocol. All 36 records belonging to the held-out module are excluded from model training. This makes the numerical result a more meaningful indicator of transfer to an unseen module than random splitting of records from the same module."
    ])
    topic(doc, "1.3 Report reading guide", [
        "A reader interested in implementation should begin with Chapters 5 and 6, which enumerate the RTL modules, testbench boundaries, scripts, input files, output files and replay commands. A reader interested in graph and ML reasoning should then read Chapters 7 and 8. Chapter 9 explains precisely what the AI copilot does and, equally importantly, what it is not allowed to do.",
        "All figures are accompanied by an explanation of their purpose. All tables are linked to an input or result file. When a metric is descriptive rather than a generalisation claim, the text says so directly. This is intentional: credibility comes from disclosed assumptions and reproducibility, not from overstatement."
    ])


def chapter2(doc):
    b.heading(doc, "2 Functional Safety RTL Analysis and AI Background", 1)
    topic(doc, "2.1 Functional-safety terminology used in this project", [
        "A fault is an abnormal condition or defect; a failure is the loss of required behaviour caused by one or more faults. Failure propagation describes how an adverse effect can move from a source function through detection and reaction functions. A safety mechanism is a means of detecting, controlling or mitigating a fault or failure.",
        "ISO 26262 is used as a vocabulary and motivation source. In an actual automotive programme, safety goals, technical safety requirements, hardware architectural metrics and evidence of verification would be produced under controlled processes. This project does not generate those complete work products, and neither OpenTitan nor Ibex is described here as ISO 26262 certified.",
        "The term safe state in this report means the endpoint of a declared research reaction path. It is a conceptual endpoint represented by a safe_state_controller node; it must not be interpreted as a proven safe-state implementation in an upstream chip."
    ])
    topic(doc, "2.2 RTL abstraction and verification evidence", [
        "RTL is a behavioural hardware description at the register-transfer level. It contains clocked processes, combinational logic, state variables, interfaces and instances. Simulation applies stimulus over time and can record waveforms that show signal transitions. Line and toggle coverage quantify which source lines and signal transitions were exercised by a particular harness.",
        "Coverage is useful as test-execution evidence but has a limited interpretation. A line executed in a testbench does not establish that every physical fault is detected; it is not diagnostic coverage. In this report coverage is therefore used as a measured target variable for the regression experiment and as a description of campaign activity.",
        "The upstream RTL sources are preserved. The controlled harnesses implement the experimental perturbation at an observation boundary. This protects traceability: the testbench can be inspected to see which stimulus or comparison was used, without claiming that the original RTL was modified."
    ])
    topic(doc, "2.3 Graph representation of safety context", [
        "A directed graph contains nodes and edges. In this project, RTL targets and conceptual safety functions are nodes. Edges express declared functional relations such as a source target feeding an alert path or a controlled monitor forwarding an alert to the aggregation node.",
        "Graph features add context that a flat RTL source file lacks. In-degree expresses how many declared upstream relations arrive at a node; out-degree expresses how many relations leave it. Propagation reach counts how far a source can conceptually influence the declared endpoint; safe-state distance captures hop count to the endpoint.",
        "The graph is intentionally declared and documented. It is not a claim that the flow extracted a complete elaborated interconnect graph from the SoC. This restriction keeps the figures interpretable and prevents the analysis from being confused with a netlist-level sign-off result."
    ])
    topic(doc, "2.4 Why Random Forest is used", [
        "The dataset is small, mixed-type and non-linear: it combines structural counts, topology features, injection parameters and observations. Random Forest is a sensible baseline because it handles such data without extensive feature scaling, tolerates interactions between features and supports feature-importance inspection.",
        "Two supervised tasks are implemented. The classifier predicts the rule-derived high, medium or low impact class. The regressor predicts line coverage. Both tasks use the same reproducibility discipline: records are grouped by module so that one module can be withheld as an unseen test group.",
        "A graph neural network is not presented as implemented. It is proposed as a future comparator once the graph is enlarged and richer independent labels are available. The current work uses graph descriptors as explicit tabular features, which is appropriate for the available controlled corpus."
    ])
    topic(doc, "2.5 Role of generative AI in the framework", [
        "The AI component is not the predictor. Numeric fault-impact estimates originate from the evaluated Random Forest workflow and graph statistics originate from deterministic code. The language model receives a structured packet only after those values are calculated.",
        "The copilot may create a concise risk explanation, select candidate mechanism identifiers from an approved taxonomy and propose a next review action. It cannot invent a mechanism identifier, alter an evidence value, execute RTL, approve a design, claim compliance or remove the mandatory human-review statement.",
        "This separation is important for industrial relevance. Generative AI is useful for making evidence more accessible to an engineer, but it must remain behind deterministic interfaces and validation rules when applied to a safety-related analysis workflow."
    ])


def chapter3(doc):
    b.heading(doc, "3 Research Problem Requirements and Scope", 1)
    topic(doc, "3.1 Research questions", [
        "RQ1: Can selected open-source RTL targets be exercised under a common, reproducible fault-evidence schema? RQ2: Can a declared source-to-safe-state graph provide interpretable propagation context? RQ3: How well does a tabular model behave when an entire RTL module is withheld? RQ4: Does the resulting evidence help rank analysis activities? RQ5: Can an LLM explanation layer be constrained so it remains subordinate to deterministic evidence?",
        "Each question is tied to artefacts in the repository. This prevents the dissertation from becoming only a conceptual discussion: the reader can trace an answer to CSV files, JSON records, figures, tests and scripts."
    ])
    rows = [["R1", "Raw evidence must be reproducible", "JSON, VCD and coverage produced per completed run"], ["R2", "Labels must be transparent", "Rule policy stored with processed rows"], ["R3", "ML must avoid target leakage", "Leave-one-module-out folds"], ["R4", "Graph assumptions must be visible", "Versioned declared safety architecture JSON"], ["R5", "AI output must be bounded", "Taxonomy validation and human-review flag"]]
    b.add_table(doc,["Requirement","Meaning","Verification evidence"],rows,[.65,2.45,3.9],8.5); b.caption(doc,"Table 3.1 Research requirements and evidence")
    b.page_break(doc)
    topic(doc, "3.2 Measurable objectives", [
        "The corpus objective is satisfied when every planned experiment is either visibly completed or visibly excluded; the current final corpus has 216 completed measurements across six targets. The simulation objective is satisfied when a run emits a provenance record plus waveform and coverage file. The analytics objective is satisfied when only completed records enter the processed dataset.",
        "The ML objective is not a target accuracy number. It is a valid held-out protocol, persisted out-of-fold predictions and reported fold variation. The prioritisation objective is an inspectable ranking calculation and a comparison to component baselines and deterministic random orderings. The AI objective is guardrail behaviour, not fluent prose quality.",
        "This choice of success criteria keeps the project aligned to an M.Tech VLSI and microelectronics dissertation: the engineering artefact and measurement chain are as important as the model output."
    ])
    topic(doc, "3.3 Inclusion and exclusion boundary", [
        "Included are the six named RTL targets, their controlled harness scenarios, static source features, declared graph annotations, 216 completed measurements, Random Forest analysis, ranking evaluation and a taxonomy-bounded copilot interface. The workflow is reproducible on the documented macOS/conda/Verilator environment.",
        "Excluded are physical defect modelling, gate-level timing analysis, extracted chip-level connectivity, silicon measurement, complete FMEDA, SPFM/LFM calculation, ASIL allocation, tool qualification, production safety mechanisms and ISO 26262 certification. These exclusions are not failures; they define a manageable and truthful research scope.",
        "The report also excludes a claim of generalisation to arbitrary SoCs. A six-target corpus is adequate for a controlled proof of workflow integration, but it is not sufficient to establish broad cross-design ML performance."
    ])
    topic(doc, "3.4 Threats to validity", [
        "Internal validity is limited by the use of harness-defined fault stimuli and label rules. The response may reflect the monitor policy as well as the selected RTL. Construct validity is limited because the declared propagation graph is an architectural hypothesis, not extracted netlist connectivity.",
        "External validity is limited by the small, high-impact-heavy dataset. Of 216 records, 190 are labelled high, 18 medium and 8 low. A ranking system can appear precise when most candidates are high impact, so Precision@K must be interpreted together with NDCG, recall and class balance.",
        "Reproducibility is strengthened by versioned source locations, deterministic seed profiles, persistent raw records and automated tests. The report retains both the strengths and the restrictions so a future examiner can judge the evidence fairly."
    ])


def chapter4(doc, mlfig):
    b.heading(doc, "4 Integrated Framework Architecture and Interfaces", 1)
    topic(doc, "4.1 Framework overview", [
        "The framework has five connected layers. Layer 1 is selected upstream RTL. Layer 2 is the controlled testbench and Verilator execution layer. Layer 3 normalises run evidence into datasets and applies declared graph annotations. Layer 4 performs ML validation and prioritisation. Layer 5 produces bounded candidate recommendation drafts for human review.",
        "The direction of information is significant. No LLM response feeds back into labels, simulation parameters or the numerical rank. This one-way flow prevents generative output from contaminating the measured dataset. The AI layer consumes evidence; it does not create evidence.",
    ], figure=(FINAL/"figures"/"bottom_up_safety_architecture.png","Figure 4.1 Controlled bottom-up safety research architecture. The edges document a declared research hypothesis, not a full extracted SoC netlist.",6.35))
    topic(doc, "4.2 AI and ML data flow", [
        "The data path begins with RTL source files and harness-controlled runs. Static source and hierarchy extraction produce structural attributes. Each run adds injection parameters, coverage, alert/reset observations and a propagation depth. The processed dataset contains the join of this evidence with graph mappings.",
        "The ML pipeline uses completed rows to train classifiers and regressors. Out-of-fold predictions are saved to file. The priority queue uses those held-out predictions rather than the training-set prediction for the same target. This is essential to keep the score closer to an independent assessment.",
        "The AI copilot is deliberately downstream. It receives only a compact packet with target, fault group, rank, graph descriptors, observed impact counts, allowed candidate mechanism identifiers and scope boundary."
    ], figure=(mlfig,"Figure 4.2 Evidence-grounded AI and ML workflow. The arrows describe information flow and control boundaries.",6.35))
    topic(doc, "4.3 Interface contracts", [
        "A contract connects every layer. Source selection defines module identity and provenance. Campaign plans define target, fault type, seed and derived injection controls. Measurement JSON stores the simulation result. Ingestion produces a CSV row. Graph annotation adds declared topology attributes. ML emits prediction and metric files. Prioritisation emits a review queue.",
        "The design uses files rather than hidden in-memory state. A CSV or JSON record can be inspected during a viva, attached to an email or consumed by a different analysis tool. This is a practical CAD-flow characteristic: downstream stages have stable interface artefacts rather than an undocumented manual handoff."
    ], table=(["Interface","Input","Output","Why it exists"],[ ["Campaign","scope JSON + seed","planned row","Reproducible experiment identity"],["Simulation","planned row + harness","JSON/VCD/LCOV","Measured execution evidence"],["Ingestion","completed JSON","processed CSV","Common ML schema"],["ML","processed CSV","OOF metrics/predictions","Independent risk input"],["Copilot","queue + taxonomy","validated draft","Human-readable review aid"]],[1.1,1.7,1.7,2.5],"Table 4.1 Layer interfaces and their artefacts"))
    topic(doc, "4.4 Safety architecture interpretation", [
        "Timing, memory, compute and safety functions are represented as a conceptual SoC boundary. OpenTitan aon_timer represents a timing/watchdog-related analysis target. sram_ctrl represents memory-integrity analysis. alert_handler represents alert aggregation and reaction. Ibex ALU, load-store unit and CSR registers represent datapath, memory-access and control-path analysis targets.",
        "For the Ibex paths, the ibex_fault_monitor is a conceptual detection boundary created by the controlled harness. It is not claimed as a native production Ibex module. The model permits a uniform propagation story: local source → detection boundary → alert handler → safe-state controller.",
        "This architectural model supports a bottom-up explanation: a fault scenario begins at a lower-level unit, crosses a declared detection boundary, reaches an alert aggregation function and ultimately reaches the conceptual reaction endpoint."
    ])


def chapter5(doc):
    b.heading(doc, "5 Open Source RTL Corpus and Module Level Study", 1)
    targets = [
        ("5.1 OpenTitan aon_timer", "The always-on timer is used as a timing and progress-supervision analogue. Controlled scenarios include threshold_offset, counter_stuck and reset_timing. The safety interpretation is that an abnormal timing or progress condition requires timely observation and appropriate reaction review. The result is a harness-level observable, not a claim that the upstream timer implements an automotive watchdog mechanism."),
        ("5.2 OpenTitan sram_ctrl", "The SRAM controller is used as a memory-integrity analogue. Controlled scenarios include data_bit_flip, integrity_bit_flip and reset_during_operation. The experiment asks whether a memory-related abnormal condition is made visible at the declared alert/reaction boundary. Candidate mechanism reasoning maps integrity-related cases to a memory_integrity_monitor review."),
        ("5.3 OpenTitan alert_handler", "The alert handler is used as the safety-aggregation analogue. Controlled scenarios include alert_pulse, escalation_delay and ack_timing. It is a natural sink for timer and memory paths in the declared graph and a bridge to the conceptual safe-state controller. Its source complexity and central graph position are visible in the dataset."),
        ("5.4 Ibex ALU", "The ALU represents execution-datapath integrity. The controlled harness scenarios are operand_a_bit_flip, operator_corruption and result_bit_flip. A mismatch observation is converted by the controlled monitor policy into an alert/reaction signal. The harness therefore demonstrates a research detection boundary without altering or certifying the upstream core."),
        ("5.5 Ibex load store unit", "The load-store unit represents data movement and bus-error visibility. Scenarios are load_data_corruption, bus_error_masking and request_stall. These motivate candidate memory-integrity and watchdog/timeout review actions because missing integrity information or stalled progress is safety-relevant in the declared analysis context."),
        ("5.6 Ibex CS registers", "The CSR, exception and interrupt control path represents control-state integrity. Scenarios are csr_state_corruption, exception_masking and interrupt_ack_delay. The purpose is to extend the corpus beyond data corruption into control-path behaviour. The controlled monitor converts the observed boundary effect into a common alert/reaction interface."),
    ]
    for title, body in targets:
        topic(doc,title,[body,"Each target has 36 completed campaign records: three fault groups and twelve deterministic seed profiles per group. Its source-level structural attributes, graph attributes and simulation observations are attached to the same schema. This permits comparison without pretending that the modules have identical microarchitecture or verification completeness."])
    topic(doc,"5.7 Corpus composition and provenance",[
        "The corpus combines 108 existing-reference OpenTitan campaign measurements and 108 Ibex campaign measurements, for a total of 216 completed records. OpenTitan and Ibex are open-source projects used as research sources. The project records the repository role and, for Ibex, a pinned commit in the final-scope configuration.",
        "A target identifier is not merely a display label. It is a grouping variable in leave-one-module-out validation, a join key in graph annotation and a field in the activity queue. The disciplined use of a common identifier prevents accidental mixing of data from similar-sounding but different experiment contexts."
    ],figure=(FINAL/"figures"/"cross_design_campaign_composition.png","Figure 5.1 Measured cross-design campaign composition. Every displayed group consists of completed records.",5.9))
    topic(doc,"5.8 Static RTL features and what they mean",[
        "The extractor records lexical source-level measures such as source-line count, port tokens, always_ff blocks, always_comb blocks, assignments, if statements, case statements and possible instances. These are not synthesis-derived area, timing or power values. They are complexity proxies that can be extracted consistently without requiring a commercial EDA flow.",
        "The feature values are used for two purposes. First, they provide an explainable basis for comparing selected modules. Second, they offer ML inputs that may correlate with test coverage and observed response under the controlled campaign. A feature correlation is not a causal safety claim; it is an input to a data-driven prioritisation experiment."
    ])


def chapter6(doc):
    b.heading(doc,"6 Execution Structure Scripts Files and Reproducibility",1)
    topic(doc,"6.1 Execution structure overview",[
        "The project execution is organised as a sequence of small scripts rather than one opaque program. Each script has an explicit role, reads defined files and writes defined files. The sequence supports inspection during a viva: a reviewer can stop after any stage and open the corresponding output directory.",
        "The execution begins with preflight checks, corpus preparation and graph definition. It builds the campaign plan, invokes individual simulator campaigns, ingests completed records and runs analytics. Visualisation and report scripts are downstream consumers of the evidence, not sources of labels."
    ],table=(["Stage","Primary scripts","Key output"],[ ["Environment","preflight.py, capture_environment.py","Tool availability report"],["Corpus","prepare_final_corpus.py","Selected source-file records"],["Graph","build_final_safety_graph.py","Declared graph JSON/features"],["Plan","build_final_campaign_plan.py","216-row plan"],["Run","run_*_campaign.py","Raw JSON, VCD, coverage"],["Ingest","ingest_final_measurements.py","Processed 216-row dataset"],["Analyse","evaluate_final_ml.py, evaluate_prioritisation.py","Metrics and ranked queue"],["Explain","safety_copilot.py","Guarded review drafts"]],[1.05,2.85,3.1],"Table 6.1 Script-by-script execution map"))
    topic(doc,"6.2 Preflight and environment capture",[
        "preflight.py checks whether required command-line tools and selected RTL sources are available. It is a diagnostic script: it does not fabricate a success state when Verilator or coverage tooling is absent. capture_environment.py records versions and paths so that results can be interpreted in the context of the executing machine.",
        "On the MacBook workflow, the user activates the conda environment and ensures Homebrew Verilator binaries are on PATH. A visible preflight output is useful in a viva because it demonstrates the difference between Python-package readiness and hardware-simulator readiness."
    ])
    topic(doc,"6.3 Corpus preparation",[
        "prepare_final_corpus.py reads the final scope configuration and gathers the source-file records relevant to the six selected targets. Its output is a controlled corpus manifest, not a copy of a full upstream repository. The manifest defines what is inside the research boundary.",
        "This controlled selection is important. A dissertation cannot claim properties of all RTL in an upstream SoC merely because a repository was cloned. The report names the exact selected targets and records the roles they play in the controlled architecture."
    ])
    topic(doc,"6.4 Static feature and hierarchy extraction",[
        "extract_rtl_features.py scans source files for lexical structural attributes. extract_rtl_hierarchy.py supplies source-level instantiation information where available. These scripts create features that are stable enough for a proof-of-concept while acknowledging that they are not elaborated synthesis results.",
        "A reviewer should inspect rtl_structural_features.csv to see the direct source-derived counts. The file is not a model result; it is an input-evidence table. It can be opened in VS Code, Excel or MATLAB and compared against the original SystemVerilog source."
    ])
    topic(doc,"6.5 Declared safety graph construction",[
        "build_final_safety_graph.py reads the controlled architecture definition and writes graph-related outputs. The source mapping intentionally includes a provenance statement explaining which relations derive from existing controlled harness mappings and which Ibex relations are declared integration mappings.",
        "The distinction is preserved all the way to the dataset through fields such as graph_mapping_scope and propagation_mapping_scope. This allows a reader to challenge or replace assumptions without confusing them with simulator measurements."
    ])
    topic(doc,"6.6 Campaign plan construction",[
        "build_final_campaign_plan.py creates the experiment identity. Each row specifies target, fault group and seed. Each target has three fault groups; each fault group has twelve deterministic seed profiles. Thus 6 targets × 3 faults × 12 profiles = 216 planned and completed runs.",
        "A seed in this project is a deterministic parameter selector. It derives injection cycle, duration, magnitude and bit index. Seed 5 does not mean that the model has been trained five times; it means that the fifth reproducible injection profile is used. More seed profiles broaden the stimulus variation but do not by themselves guarantee independent statistical samples."
    ])
    topic(doc,"6.7 OpenTitan campaign execution",[
        "run_verilator_campaign.py drives the original controlled safety-IP harness for aon_timer, sram_ctrl and alert_handler. Each successful run creates a raw measurement record, a waveform and coverage artefacts. The JSON record captures both settings and observed outputs, making later ingestion independent from the simulator console text.",
        "The OpenTitan portion contains 108 completed records. These records form a reference part of the corpus and remain visible alongside the later Ibex records; they are not collapsed into an unexplained single score."
    ])
    topic(doc,"6.8 Ibex ALU and LSU campaign execution",[
        "run_ibex_alu_campaign.py and run_ibex_lsu_campaign.py compile the selected upstream Ibex modules with their controlled SystemVerilog testbenches. The ALU harness is concerned with execution-result integrity boundaries. The LSU harness is concerned with load-data, bus-error and progress/stall boundaries.",
        "Each script produces 36 records. The numerical evidence remains scoped to the exact harness and selected module; the project does not claim a complete processor safety assessment. This is a responsible way to extend the corpus without extending the scope beyond the implementation."
    ])
    topic(doc,"6.9 Ibex CSR campaign execution",[
        "run_ibex_csr_campaign.py executes the CSR/control-path campaign. Its associated testbench instantiates ibex_cs_registers with required upstream dependencies and applies controlled corruption/masking/delay scenarios at the testbench boundary. The campaign contributes the third 36-record Ibex block.",
        "Adding the CSR path is technically valuable because it covers a different safety-relevant mode from datapath and memory access: corrupted control state, exception visibility and delayed interrupt acknowledgement. It therefore improves the conceptual breadth of the corpus without altering the measurement contract."
    ])
    topic(doc,"6.10 Measurement ingestion and annotation",[
        "ingest_final_measurements.py accepts only completed JSON records and merges them with the structural and graph data. It does not create a row when a simulator campaign is missing. The output combined_measured_fault_dataset.csv contains 216 measured rows and fields for provenance, coverage, alert/reset, propagation, source complexity and graph context.",
        "annotate_propagation.py and related analysis scripts add explicit graph-path descriptions and propagated depth fields. The annotation is stored separately from the directly measured alert/reset signals so that an examiner can distinguish observation from interpretation."
    ])
    topic(doc,"6.11 Automated tests and evidence validation",[
        "The repository test suite verifies expected file existence, row counts, output metadata, scope statements and key invariants. It is not a substitute for hardware verification; it is a software-quality gate for the analysis pipeline. Passing tests demonstrate that the scripts and data interfaces remain coherent after modifications.",
        "The project should be demonstrated with python -m pytest -q. The viva explanation should state what this proves: the project pipeline's programmed checks pass. It does not prove that the selected RTL is free of defects or that it meets a safety standard."
    ])
    topic(doc,"6.12 Final corpus seed sensitivity",[
        "The final analysis derives a seed profile table from all 216 completed records. Every fault group has twelve deterministic profiles. Across the 18 target/fault groups, the profile provides ten distinct injection cycles, three distinct durations, four distinct magnitudes and twelve distinct bit indices. This demonstrates planned stimulus variation without treating a seed identifier as an ML feature.",
        "The second panel aggregates the measured alert and reset response rate by seed across all fault groups. It answers a different question: whether the deterministic profile changes the observed controlled-harness response. The figure is evidence of reproducible variation, not a claim of twelve independent samples from a physical population."
    ],figure=(FINAL/"figures"/"final_seed_sensitivity.png","Figure 6.2 Final-corpus seed sensitivity. Seeds select reproducible injection profiles and are excluded from the ML input feature set.",6.35))
    topic(doc,"6.13 End to end evidence lineage",[
        "The evidence-lineage figure gives the most concise answer to the viva question, where did a result come from? The path begins with selected source RTL and a campaign plan, proceeds through a Verilator harness, and stores raw JSON, VCD and coverage artefacts before ingestion. The combined dataset is the controlled interface between simulation and analytics.",
        "The lower path deliberately separates learning and recommendation from acquisition. Leave-one-module-out predictions are generated only after the measured corpus exists. The priority queue and candidate mechanisms are therefore derived outputs. The guarded AI draft is last because it may explain a review item but it may not change a simulator observation, graph mapping or numerical ML result."
    ],figure=(FINAL/"figures"/"final_execution_evidence_lineage.png","Figure 6.3 Execution evidence lineage. Each box corresponds to a saved project interface, allowing an examiner to trace a visual back to a source file or measured record.",6.45))
    topic(doc,"6.14 Representative seed timing evidence",[
        "The timing figure selects seed 1 and seed 5 from one controlled fault family for each of the six targets. A black point marks injection, a green point marks recorded alert observation and a red square marks recorded reset observation. The horizontal line is an event-summary aid; the actual signal transitions remain available in the corresponding VCD waveform files.",
        "This visual makes the meaning of seed variation concrete. Changing seed changes a deterministic fault profile, including timing and other injection controls. It should not be presented as repeated ML training or as proof of independent physical samples. Its value is reproducible stimulus diversity and an auditable connection between run settings and observed response."
    ],figure=(FINAL/"figures"/"final_seed_1_vs_5_timing.png","Figure 6.4 Representative event timing for seed 1 and seed 5. This is an event summary; VCD files remain the waveform-level evidence.",6.35))


def chapter7(doc):
    b.heading(doc,"7 Graph Based Safety Analysis and Failure Propagation",1)
    topic(doc,"7.1 Bottom-up failure-propagation concept",[
        "The graph asks a focused question: if a controlled fault stimulus is observed at a source target, which declared detection, aggregation and reaction functions are relevant to its analysis? The answer is represented as a path. For example, a CPU source can flow through the conceptual ibex_fault_monitor, then alert_handler, then safe_state_controller.",
        "This representation supports both technical explanation and prioritisation. A source that is farther from the endpoint or traverses more declared intermediates may need different review attention from a source that already sits at the alert aggregation boundary. The depth value is a research descriptor, not a physical-time measurement."
    ],figure=(FINAL/"figures"/"bottom_up_safety_architecture.png","Figure 7.1 Controlled graph used to explain bottom-up propagation. The graph is declared and its provenance is stored with the outputs.",6.35))
    topic(doc,"7.2 Node and edge semantics",[
        "aon_timer, sram_ctrl, alert_handler, ibex_alu, ibex_load_store_unit and ibex_cs_registers are RTL target nodes. ibex_fault_monitor and safe_state_controller are conceptual safety nodes. The monitor is a controlled detection boundary in the testbench architecture; the safe-state controller is the declared reaction endpoint.",
        "Edges are typed by relations such as alert, exception_or_interrupt_detection, bus_or_integrity_detection, execution_result_detection, cpu_fault_alert and reset_or_safe_state. An edge relation makes the propagation assumption readable. It does not prove a signal connection in all SoC configurations."
    ])
    topic(doc,"7.3 Graph features used by ML and ranking",[
        "The dataset includes graph_in_degree, graph_out_degree, graph_safe_state_distance, graph_reaches_safe_state and graph_propagation_hops. These are compact numerical descriptions of the declared topology. A source may have no in-degree because it starts a path but still have a reachable safe-state endpoint through downstream edges.",
        "For ranking, connectivity and propagation contribute 0.20 each. Criticality contributes 0.25 because engineering concern should not be discarded merely because a source has a simple graph position. Complexity contributes 0.15 as a proxy for analysis effort. Held-out ML risk contributes 0.20 as an evidence-derived prioritisation signal."
    ],table=(["Feature","Meaning","Use in framework"],[ ["in degree","Declared upstream relations","Contextual exposure"],["out degree","Declared downstream relations","Potential influence routes"],["safe state distance","Hop count to endpoint","Reaction-path context"],["reaches safe state","Path exists in declared graph","Filter/interpretation"],["propagation hops","Annotated path length","Priority component"]],[1.7,2.5,2.8],"Table 7.1 Controlled graph feature semantics"))
    topic(doc,"7.4 Measured and annotated propagation",[
        "Measured observables are alert_seen, reset_seen, alert_cycle and reset_cycle when available. Annotated attributes are graph path, graph hops and propagation mapping scope. The model does not silently merge these categories: a dataset reader can inspect whether a value originated from Verilator or the controlled architecture configuration.",
        "The derived impact label uses reset or observed/annotated depth threshold as part of the policy. This policy creates a reproducible supervised label but should not be mistaken for a universal severity scale. A different safety programme could specify another label policy and rerun the same workflow."
    ])
    topic(doc,"7.5 Safety mechanisms and propagation response",[
        "The mechanism taxonomy connects fault families to review candidates. Timing/stall conditions map to a watchdog_timeout_monitor candidate; integrity and bus-error conditions map to memory_integrity_monitor; alert scenarios map to alert_integrity_monitor; CSR scenarios map to control_state_monitor; ALU scenarios map to execution_result_monitor. safe_state_reaction_review is available where a high-impact reaction path needs human examination.",
        "The taxonomy does not change RTL. It is a knowledge layer that makes the queue actionable: an engineer can see not only which scenario ranks highly, but also which class of safety mechanism should be reviewed. Any actual safety-mechanism design would require system-specific independence, diagnostic, timing and verification evidence beyond this project."
    ])
    topic(doc,"7.6 Cross target fault response matrix",[
        "The response matrix places every target and controlled fault family in one view. The heatmap reports three values from completed records: high-impact-label rate, alert-observed rate and reset-observed rate. The bar panel reports mean propagation depth, which is a declared graph annotation rather than a measured time or physical distance.",
        "This distinction is useful in a safety-analysis discussion. A row with a strong observed response can be traced to raw measurement records, while its propagation-path interpretation can be traced to the graph configuration. The figure therefore supports bottom-up review without conflating testbench observables with an assumed full-SoC netlist."
    ],figure=(FINAL/"figures"/"final_fault_response_matrix.png","Figure 7.2 Fault-response matrix. Colour values are derived from measured campaign records; propagation-depth bars are declared graph annotations.",6.4))


def chapter8(doc, mlfig):
    b.heading(doc,"8 Machine Learning Implementation Models and Validation",1)
    topic(doc,"8.1 Supervised learning task definition",[
        "The classifier target is fault_impact_class. Its classes are high, medium and low, derived after simulation using the documented policy. The regression target is line_coverage, a numeric harness-execution measurement. Both tasks consume the processed dataset rather than raw console text.",
        "The use of two tasks makes the ML layer broader than a single label predictor. Classification estimates a discrete review-impact class; regression estimates how much source execution was observed. The two outputs are interpreted separately because coverage and safety effect are not the same physical quantity."
    ],figure=(mlfig,"Figure 8.1 Machine-learning evidence flow. Random Forest sits between the processed dataset and the evidence-based ranking, while the LLM remains downstream.",6.35))
    topic(doc,"8.2 Input feature groups",[
        "Feature groups include fault-injection controls such as cycle, duration, magnitude and bit index; measured or campaign descriptors; static source complexity measures; graph descriptors; and target context. The feature list is deliberately inspectable in the processed CSV so that any future reviewer can repeat an ablation or remove a disputed field.",
        "Potential leakage is controlled by the module holdout protocol. Features that would encode the answer directly should not be used to predict that answer. The report does not claim a causal interpretation from Random Forest feature importance; importance is an indication of split utility within this corpus."
    ],table=(["Feature group","Examples","Reason"],[ ["Injection controls","cycle, duration, magnitude, bit index","Define controlled profile"],["RTL lexical","source lines, always blocks, if/case counts","Complexity proxy"],["Graph","degree, reach, distance","Topology context"],["Measured evidence","alert/reset/depth for label policy","Traceable target derivation"],["Campaign context","target and design family","Grouping/provenance"]],[1.4,2.8,2.8],"Table 8.1 Feature groups and intended role"))
    topic(doc,"8.3 Leave-one-module-out protocol",[
        "The evaluation creates six folds. Each fold holds out all 36 rows of one module. The model trains on the remaining five module groups and predicts the unseen group. This is stronger than a random row split because records sharing the same target, source statistics and harness behaviour are not distributed across training and test partitions.",
        "The protocol is implemented with a group-based splitter and persists final_oof_predictions.csv. The priority calculation can therefore use the predicted risk for each fault group without referring to the training-set fit for that group. This is the most important ML integrity property of the current workflow."
    ])
    topic(doc,"8.4 Classification metrics",[
        "Macro F1 computes the F1 score for each class and then averages them without allowing the majority high class to dominate the summary. It is selected because the dataset is imbalanced. A macro F1 near one would mean strong balanced class discrimination; current fold values range substantially, so no such broad claim is made.",
        "The report retains the fold-by-fold metric rather than hiding variation behind one average. This helps an examiner see that generalisation differs by withheld module. For a small research corpus, variation is an expected finding and a reason to extend the dataset."
    ])
    topic(doc,"8.5 Regression metrics",[
        "Coverage MAE is the mean absolute error between predicted and measured line coverage, expressed in percentage points. It evaluates whether static, graph and profile information capture some of the behaviour of the controlled coverage outcome. It does not mean the model predicts coverage of the complete upstream design.",
        "The fold MAE ranges from approximately 1.34 to 14.13 percentage points. This variation indicates that the relationship is target dependent. The appropriate use is an exploratory analysis feature, not an automated test-closure decision."
    ])
    topic(doc,"8.6 Feature importance and ablation interpretation",[
        "The analysis can export Random Forest feature-importance values and compare feature subsets. An importance value measures the contribution of a feature to tree impurity reduction within the fitted ensemble. It does not prove that a structural property causes a particular failure propagation outcome.",
        "A defensible dissertation presentation is: static and topology features give the model structured context; held-out results test transfer across modules; a future balanced corpus is needed before concluding which feature family is generally most valuable. This avoids the common error of treating a small-model importance chart as physical proof."
    ])
    topic(doc,"8.7 ML implementation scripts",[
        "train_models.py implements the foundational training flow. evaluate_ml_protocol.py and evaluate_final_ml.py run the held-out protocol and produce final metrics and prediction files. compare_ml_models.py is available for comparison work. The scripts consume processed data and write model results under results; they do not run the simulator.",
        "This separation of simulation and ML is deliberate. It means a model experiment can be repeated, changed or audited without silently regenerating labels. Conversely, a new simulator campaign can be ingested before any model is retrained, preserving the distinction between evidence acquisition and learning."
    ])
    topic(doc,"8.8 Cross-module baseline comparison",[
        "The final corpus compares three classifiers and three regressors under the same six-fold leave-one-module-out protocol. The classification baselines are Dummy most frequent, logistic regression and Random Forest. The regression baselines are Dummy mean, Ridge and Random Forest. This provides the correct comparison context for the Random Forest result: it is not reported in isolation.",
        "Mean classification macro F1 is 0.549 for Dummy most frequent, 0.548 for logistic regression and 0.609 for Random Forest. Mean coverage MAE is 9.10 percentage points for Dummy mean, 35.70 for Ridge and 8.70 for Random Forest. The improvement is modest but measurable in this small controlled corpus; the variation across held-out modules remains a central limitation."
    ],figure=(FINAL/"figures"/"final_lomo_model_comparison.png","Figure 8.2 Six-fold leave-one-module-out baseline comparison. Random Forest is the strongest classifier baseline in the current controlled corpus; this is not a production-generalisation claim.",6.3))
    topic(doc,"8.9 Out of fold class prediction diagnostic",[
        "The confusion matrix contains only out-of-fold predictions. Each record was classified by a model trained without the corresponding module, so the matrix is not a resubstitution result. The large high-class row is also a direct visual warning that the corpus is imbalanced: 190 of 216 measured records are labelled high.",
        "The matrix shows that the present classifier predominantly identifies the high class, while low and medium examples remain sparse. This is evidence for an honest conclusion: Random Forest improves the selected baseline summary in this corpus, but balanced benign and intermediate cases are required before a safety-critical classifier could be evaluated more broadly."
    ],figure=(FINAL/"figures"/"final_oof_confusion_matrix.png","Figure 8.3 Out-of-fold impact-class confusion matrix. The row totals expose the high-impact class imbalance rather than hiding it.",5.8))
    topic(doc,"8.10 Out of fold coverage regression diagnostic",[
        "The coverage scatter plot compares recorded line coverage with the out-of-fold prediction for each run. The diagonal represents exact agreement. Points are coloured by source design family and the displayed 8.70 percentage-point MAE is the overall record-level out-of-fold diagnostic; the formal six-fold mean is reported separately in the baseline table.",
        "The spread around the diagonal demonstrates why the regression output is treated as a triage indicator instead of test-closure evidence. It may help identify where simulation attention is useful, but it cannot replace coverage sign-off or establish coverage of the complete upstream OpenTitan or Ibex design."
    ],figure=(FINAL/"figures"/"final_oof_coverage_scatter.png","Figure 8.4 Held-out coverage regression diagnostic. The dashed line is perfect prediction; scatter is retained to show target-dependent error.",5.9))


def chapter9(doc):
    b.heading(doc,"9 AI Safety Copilot Integration and Guardrails",1)
    topic(doc,"9.1 What AI integration means in this project",[
        "AI integration is not defined as attaching a chat interface to the project. It is defined as a controlled decision-support interface built on top of deterministic evidence. The framework composes an evidence packet for each ranked activity, gives it to a provider and validates the returned structured recommendation against a permitted taxonomy.",
        "The implemented local provider is Ollama with llama3.2, when available. A deterministic demonstration provider exists so the safety-copilot logic can be tested without network access or model variability. An optional OpenAI Responses API adapter may be configured separately; API credentials are intentionally not stored in the project."
    ])
    topic(doc,"9.2 Evidence packet received by the copilot",[
        "The packet contains target, fault type, analysis rank, priority score, priority basis, campaign state, graph degree/reach/distance, out-of-fold high-risk probability, measured record counts, alert/reset counts, impact-class counts, allowed mechanisms and the required scope statement.",
        "The packet is compact by design. It avoids giving the LLM arbitrary repository access or allowing it to infer data from unobserved signals. A reviewer can store or display the packet next to the returned draft, making the AI contribution auditable rather than mysterious."
    ])
    topic(doc,"9.3 Guardrails and validation",[
        "The validation contract requires a risk summary, evidence-used text, an allowed list of mechanism IDs, a next verification action, human_review_required=true and the unaltered scope statement. If the model suggests an identifier outside the supplied taxonomy, omits human review or changes the scope boundary, the record is rejected.",
        "This is a meaningful integration control. In actual local-model output, drafts that altered the required scope statement were rejected. The project treats that as evidence that the guardrail is active, not as a reason to silently repair an LLM answer and present it as accepted."
    ])
    topic(doc,"9.4 Candidate mechanism recommendation flow",[
        "The deterministic recommender first narrows possible mechanisms from target role and fault family. For example, a request_stall scenario can surface watchdog_timeout_monitor and safe_state_reaction_review; a bus_error_masking scenario can surface memory_integrity_monitor. The LLM may explain this selection but may not add an unsupported mechanism.",
        "This two-stage design is safer than asking a model to invent a safety mechanism from natural language. The deterministic taxonomy establishes the permitted domain; the LLM makes evidence more readable and can help prepare a review checklist."
    ])
    topic(doc,"9.5 What the AI copilot does not do",[
        "It does not run Verilator, modify SystemVerilog, calculate numerical safety metrics, approve a mechanism, determine ASIL, create certification evidence, accept a requirement or waive a verification test. It does not replace a safety manager, design owner or independent reviewer.",
        "The correct viva statement is: AI is integrated as a bounded explanation and candidate-recommendation agent whose outputs are tied to structured measured evidence and rejected when they violate the contract. The Random Forest and graph pipeline remain the evaluated quantitative components."
    ])


def chapter10(doc, data, lomo, priority):
    b.heading(doc,"10 Measured Results Interpretation and Discussion",1)
    topic(doc,"10.1 Campaign completeness and result lineage",[
        "The final processed corpus contains 216 completed records: 36 records for each of six targets. Each record has a target, fault type, seed profile, completion status, measurement source, line/toggle coverage, alert/reset observations, propagation attributes and provenance fields. The raw JSON, VCD waveform and coverage artefact location are retained.",
        "This is the primary execution proof. A plot alone can be regenerated incorrectly; a chain from plan to raw JSON to processed row to figure is much more persuasive. The report's appendices name the exact folders that should be shown in a live demonstration."
    ])
    topic(doc,"10.2 Impact-label distribution",[
        "The current distribution is 190 high, 18 medium and 8 low labels. This demonstrates that the campaign successfully excites many observable high-impact conditions under the project label policy. It also creates a limitation: high precision can occur even for a weak ranker because most candidates are high.",
        "The next corpus should deliberately include no-effect and low-impact controls. A balanced corpus is not cosmetic; it makes false positives, false negatives and ranking benefit easier to measure. Until then, the present result should be described as a fault-focused controlled benchmark."
    ])
    rows=[[r.held_out_module,int(r.rows),f"{r.macro_f1:.3f}",f"{r.coverage_mae_pp:.2f}"] for r in lomo.itertuples(index=False)]
    rows.append(["Mean across six folds",36,f"{lomo.macro_f1.mean():.3f}",f"{lomo.coverage_mae_pp.mean():.2f}"])
    topic(doc,"10.3 Held-out ML result table",[
        "The table shows the full module-holdout result. Macro F1 ranges from 0.455 to 0.826; mean macro F1 is 0.609 across the six folds. Coverage MAE ranges from 1.34 to 14.13 percentage points; mean MAE is 8.70 points. These figures are descriptive of the controlled corpus and should not be converted into a claim of general-purpose SoC prediction.",
        "The correct interpretation is that there is measurable but variable cross-module signal. This justifies the use of held-out risk as one component of a review order, while motivating wider data collection and design-family holdout in future work."
    ],table=(["Held-out module","Rows","Macro F1","Coverage MAE pp"],rows,[2.45,.7,1.1,2.75],"Table 10.1 Leave-one-module-out Random Forest metrics"))
    topic(doc,"10.4 Priority queue interpretation",[
        "The priority queue merges five disclosed components: criticality 0.25, connectivity 0.20, propagation impact 0.20, analysis complexity 0.15 and out-of-fold ML impact 0.20. It should be read as an ordered analysis plan. A higher rank says inspect this candidate earlier; it does not assign an automotive severity or approve a design decision.",
        "The plotted queue makes the contribution visible to an examiner. A strong viva demonstration opens the CSV row for one rank, identifies its measured observations and graph path, then explains which taxonomy candidate will be reviewed."
    ],figure=(FINAL/"figures"/"ai_safety_analysis_priority_queue.png","Figure 10.1 Generated safety-analysis activity queue. Scores are research triage values, not certified safety metrics.",6.35))
    rows=[]
    for method in ["combined","graph_only","ml_only","random"]:
        x=priority[(priority.method==method)&(priority.k==50)].iloc[0]
        rows.append([method.replace("_"," "),f"{x.precision_at_k:.3f}",f"{x.recall_at_k:.3f}",f"{x.ndcg_at_k:.3f}",f"{x.runs_to_first_high:.2f}"])
    topic(doc,"10.5 Ranking comparison and calibration finding",[
        "At K=50, ML-only has Precision@K 0.900 and NDCG@K 0.913. The deterministic random baseline has Precision@K 0.879 and NDCG@K 0.877. Graph-only and combined variants are also reported. The combined score is lower than ML-only at K=50 in this dataset; this is retained as a calibration finding rather than hidden.",
        "The high random precision is expected from the 190/216 high-impact class balance. NDCG and the complete set of K values provide additional context. The credible conclusion is not that the final formula is optimal; it is that the project has an explicit, testable prioritisation mechanism whose weights and components can be improved with additional balanced evidence."
    ],table=(["Method","Precision at 50","Recall at 50","NDCG at 50","Runs to first high"],rows,[1.55,1.35,1.2,1.15,1.75],"Table 10.2 Prioritisation comparison at K=50"),figure=(FINAL/"figures"/"prioritisation_evaluation.png","Figure 10.2 Ranking-evaluation plot. The result exposes both ML-only signal and the need to calibrate the combined score.",6.2))
    topic(doc,"10.6 Evidence of safety-mechanism candidates",[
        "The candidate-recommendation output does not assert that a mechanism has been implemented. It maps an evidence packet to a review candidate. For example, memory corruption or bus-error masking can lead to memory_integrity_monitor review; a timing stall can lead to watchdog_timeout_monitor review; an alert aggregation issue can lead to alert_integrity_monitor review.",
        "The value of this layer is traceable next-step guidance. It connects RTL evidence and model rank to a safety-analysis activity that an engineer can verify. A candidate must still be assessed for diagnostic coverage, independence, timing, fault reaction and implementation feasibility."
    ])
    topic(doc,"10.7 Integrated KPI dashboard",[
        "The final KPI dashboard consolidates campaign completeness, class distribution, coverage, held-out Random Forest variation, taxonomy candidates and the top-ten review queue. It is not a replacement for the individual evidence files; it is a navigation view that directs an examiner to the relevant source CSV or JSON artefact.",
        "The dashboard makes two findings immediately visible. First, all six targets have 36 completed records. Second, the high-impact-heavy label distribution must be considered when interpreting performance and ranking precision. The dashboard is therefore useful both as a communication tool and as a reminder of the dataset's current limitations."
    ],figure=(FINAL/"figures"/"final_kpi_dashboard.png","Figure 10.3 Final dissertation KPI dashboard. Each panel is derived from final-corpus CSV outputs and is subject to the stated controlled-research scope.",6.35))
    topic(doc,"10.8 Final rule-based candidate recommendations",[
        "The completed six-target queue produces 41 candidate recommendation records across 18 ranked target/fault groups. The number exceeds 18 because some scenarios appropriately map to both a fault-specific candidate and the general safe_state_reaction_review candidate. The recommendation engine is deterministic and its taxonomy is versioned in final_dissertation/safety_mechanism_taxonomy.json.",
        "The recommendation record includes rank, target, fault type, campaign state, priority score, out-of-fold evidence state, candidate mechanism identifier and purpose. The LLM copilot is downstream of this output and can only select from the permitted candidates in its supplied evidence packet."
    ],table=(["Candidate family","Representative controlled fault family","Purpose of review"],[ ["watchdog timeout monitor","counter/timing/stall","Check missing or delayed progress detection"],["memory integrity monitor","integrity/bus-error","Check error indication visibility"],["execution result monitor","operand/operator/result","Check independent execution-result detection"],["CSR access-control monitor","CSR/exception/interrupt","Check control-state and exception visibility"],["alert integrity monitor","pulse/escalation/ack","Check delivery and acknowledgement integrity"],["safe-state reaction review","high-impact path","Check the declared reaction path"]],[1.9,2.25,2.85],"Table 10.3 Rule-based candidate mechanism families and their controlled purpose"))


def chapter11(doc):
    b.heading(doc,"11 Conclusions Limitations and Final Dissertation Extension",1)
    topic(doc,"11.1 Conclusions",[
        "The implemented workflow provides a credible M.Tech research prototype because it integrates VLSI RTL artefacts, simulation, data engineering, graph modelling, ML validation, ranking and bounded AI explanation. It creates a reproducible bridge from a SystemVerilog campaign to an engineering review queue.",
        "The strongest evidence is the traceability chain: six named open-source targets, 216 completed measurements, raw provenance records, waveform and coverage artefacts, a processed feature dataset, module-holdout metrics, priority evaluation, mechanism taxonomy and automated tests. The approach is technically richer than a standalone classification notebook because every result remains connected to RTL execution."
    ])
    topic(doc,"11.2 Limitations retained in the final report",[
        "The small corpus, class imbalance, declared graph, harness-boundary fault models and lack of full safety lifecycle work products limit the scope. The report does not conceal them. A dissertation that represents these limits clearly is stronger than one that substitutes ISO 26262 terminology for missing certification evidence.",
        "The AI interface is also limited by design. Its output is assistive and guarded. The reported implementation deliberately keeps generative text outside the numerical prediction and simulation loops so that it cannot silently change a measured result."
    ])
    topic(doc,"11.3 Recommended final extension",[
        "The next scientific step is a larger, balanced corpus with deliberately benign/no-effect cases and a truly independent design family. The evaluation should compare static-feature Random Forest, graph-feature Random Forest and a graph neural network using both leave-one-module-out and leave-one-design-family-out splits.",
        "A stronger safety-analysis study would also add transparent fault-model rationale, formal property checks, architecture extraction from elaborated connectivity where possible, confidence calibration, false-negative review and a human-in-the-loop assessment of whether the queue actually reduces review effort. These additions build on the present pipeline rather than discarding it."
    ])
    topic(doc,"11.4 Viva-ready evidence narrative",[
        "Start with a selected module and controlled fault scenario. Show the planned row, run JSON, waveform/coverage file and processed dataset row. Then show the graph path and the derived label. Next show the module-holdout prediction and queue rank. Finally show the taxonomy candidate and, if desired, the guardrailed copilot draft. This sequence demonstrates execution, interpretation and boundaries in one coherent story.",
        "When questioned about AI, state that it is a bounded downstream assistant. When questioned about ML, state that it is evaluated with group holdout and is deliberately presented as a small-corpus triage signal. When questioned about ISO 26262, state that the project is aligned to its vocabulary and analysis intent but does not claim certification."
    ])


def add_appendices(doc):
    b.heading(doc,"Appendix A Live Execution Commands",1)
    b.p(doc,"The following commands are suitable for a VS Code terminal. The project directory and environment names must match the local installation. If verilator_coverage is not found, verify Homebrew installation and the PATH export before running the campaign.")
    for c in ["conda activate myproject_mtech","cd /Users/sinchanac/Documents/myproject_mtech","export PATH=\"/opt/homebrew/bin:/opt/homebrew/opt/verilator/bin:$PATH\"","verilator --version","verilator_coverage --version","make -C rtl_cad PYTHON=\"$(which python)\" final-phase1","make -C rtl_cad PYTHON=\"$(which python)\" ibex-evidence","make -C rtl_cad PYTHON=\"$(which python)\" priority-evaluation","python -m pytest -q","python rtl_cad/scripts/safety_copilot.py --provider ollama --model llama3.2 --limit 18"]:
        q=b.p(doc,c); q.paragraph_format.left_indent=b.Inches(.3)
        for r in q.runs:r.font.name="Courier New";r.font.size=b.Pt(9)
    b.page_break(doc)
    b.heading(doc,"Appendix B Evidence File Inventory",1)
    rows=[["Campaign plan","dataset/final/plans/","Experiment definitions"],["Raw records","dataset/final/raw/final_*.json","Per-run provenance and observations"],["Processed dataset","dataset/final/processed/combined_measured_fault_dataset.csv","216 measured ML-ready records"],["Waveforms","results/final/waves/*.vcd","Signal transitions"],["Coverage","results/final/coverage/*.info","LCOV execution evidence"],["ML","results/final/ml/","OOF predictions and metrics"],["ML baselines","results/final/ml_comparison/","Six-fold LOMO baseline comparison"],["Seed sensitivity","results/final/seed_sensitivity/","Profiles and response-rate evidence"],["Ranking","results/final/prioritisation/","Queue and comparison results"],["Recommendations","results/final/recommendations/","41 taxonomy candidates with scope metadata"],["Copilot","results/final/llm/","Packets, drafts and guardrail results"]]
    b.add_table(doc,["Evidence","Folder/file","Purpose"],rows,[1.35,3.15,2.5],8.5);b.caption(doc,"Table A.1 Evidence-file inventory")
    b.page_break(doc)
    details=[
        ("Appendix C Script Detail preflight and corpus preparation",[("preflight.py","Checks tool and source availability before analytics."),("capture_environment.py","Captures executable and environment context."),("prepare_final_corpus.py","Builds the six-target controlled corpus manifest."),("extract_rtl_features.py","Counts source-level RTL constructs.")]),
        ("Appendix D Script Detail graph and campaign planning",[("build_final_safety_graph.py","Writes the declared graph and features."),("build_final_campaign_plan.py","Creates target/fault/seed run records."),("build_safety_graph.py","Supports original safety graph creation."),("extract_rtl_hierarchy.py","Collects source-level hierarchy attributes.")]),
        ("Appendix E Script Detail simulation runners",[("run_verilator_campaign.py","Runs original OpenTitan controlled campaign."),("run_ibex_alu_campaign.py","Runs ALU controlled scenarios."),("run_ibex_lsu_campaign.py","Runs LSU controlled scenarios."),("run_ibex_csr_campaign.py","Runs CSR control-path controlled scenarios.")]),
        ("Appendix F Script Detail ingestion and propagation",[("ingest_final_measurements.py","Validates completed records and builds final CSV."),("annotate_propagation.py","Adds declared path/hop annotations."),("analyze_propagation.py","Summarises propagation evidence."),("verify_measurement_metadata.py","Checks required measurement metadata.")]),
        ("Appendix G Script Detail machine learning",[("train_models.py","Foundation tabular ML training."),("evaluate_final_ml.py","Runs final module-holdout evaluation."),("evaluate_ml_protocol.py","Evaluates ML protocol outputs."),("compare_ml_models.py","Supports model comparison experiments.")]),
        ("Appendix H Script Detail prioritisation and recommendation",[("prioritize_final_safety_analysis.py","Builds evidence-based analysis queue."),("evaluate_prioritisation.py","Compares queue methods and random baseline."),("recommend_safety_mechanisms.py","Maps fault contexts to taxonomy candidates."),("safety_copilot.py","Calls optional provider and validates structured output.")]),
        ("Appendix I Testbenches and RTL interfaces",[("safety_campaign_tb.sv","Original safety-IP controlled harness."),("ibex_alu_campaign_tb.sv","ALU interface and controlled perturbation boundary."),("ibex_lsu_campaign_tb.sv","LSU interface and controlled perturbation boundary."),("ibex_csr_campaign_tb.sv","CSR interface and controlled perturbation boundary.")]),
        ("Appendix J Test Cases and What They Prove",[("Automated Python tests","Validate files, row counts, metadata and expected scope strings."),("Verilator run","Executes the selected RTL/harness and emits evidence artefacts."),("Seed-profile variation","Changes deterministic injection cycle/duration/magnitude/bit index."),("LOMO fold","Tests ML on a target excluded from its training set."),("Guardrail validation","Rejects unsafe or malformed copilot recommendations.")]),
    ]
    for title, items in details:
        b.heading(doc,title,1)
        b.p(doc,"This appendix records the execution purpose of the following artefacts. The descriptions identify the script contract rather than claiming hardware verification beyond the controlled research scope.")
        b.add_table(doc,["File","What it does"],items,[2.7,4.3],9); b.page_break(doc)
    b.heading(doc,"Appendix K Safety Mode Mapping",1)
    rows=[["Timing/progress","aon_timer, ibex LSU","threshold/counter/reset or request stall","watchdog/timeout review"],["Memory integrity","sram_ctrl, ibex LSU","data/integrity/bus-error issues","integrity-monitor review"],["Alert aggregation","alert_handler","pulse/escalation/ack timing","alert-integrity review"],["Execution integrity","ibex ALU","operand/operator/result corruption","execution-result review"],["Control-path integrity","ibex CSR","CSR/exception/interrupt timing","control-state review"]]
    b.add_table(doc,["Safety-related mode","Target","Controlled scenario","Candidate analysis action"],rows,[1.4,1.25,2.3,2.05],8.5);b.caption(doc,"Table K.1 Safety-related modes used in the controlled research workflow")
    b.p(doc,"The mapping describes analytical intent. It should not be interpreted as a declaration that these targets contain, or have been certified with, the named automotive safety mechanisms.")


def add_references(doc):
    b.heading(doc,"References",1)
    for x in [
        "[1] ISO, ISO 26262 Road vehicles Functional safety, second edition, 2018.",
        "[2] lowRISC, OpenTitan open source silicon root of trust, https://github.com/lowRISC/opentitan, accessed November 2026.",
        "[3] lowRISC, Ibex RISC V core, https://github.com/lowRISC/ibex, accessed November 2026.",
        "[4] W. Snyder et al., Verilator, https://www.veripool.org/verilator/, accessed November 2026.",
        "[5] L. Breiman, Random Forests, Machine Learning, vol. 45, pp. 5–32, 2001.",
        "[6] F. Pedregosa et al., Scikit-learn Machine Learning in Python, Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[7] A. Hagberg, D. Schult and P. Swart, Exploring Network Structure, Dynamics, and Function using NetworkX, Proceedings of SciPy, 2008.",
        "[8] OpenAI, Python API Reference, Responses API, https://developers.openai.com/api/reference/python, accessed November 2026. Used only for the optional provider-adapter interface.",
        "[9] O. Ronneberger et al. and related graph-learning literature should be added in the final extension if a GNN implementation is included; a GNN is not claimed in this version of the report.",
    ]: b.p(doc,x)
    b.page_break(doc)
    b.heading(doc,"Glossary",1)
    rows=[["ASIL","Automotive Safety Integrity Level; used only as standards vocabulary in this project."],["Controlled harness","Testbench environment that applies defined perturbations and records observables."],["Fault impact class","High/medium/low label derived from the stated project rule."],["LCOV","Coverage data format generated by Verilator coverage tooling."],["LOMO","Leave-one-module-out validation group split."],["NDCG","A ranked-list measure that rewards placing relevant items early."],["Out-of-fold","Prediction for a record from a model not trained on that group."],["VCD","Value Change Dump waveform showing simulated signal transitions."]]
    b.add_table(doc,["Term","Meaning"],rows,[1.8,5.2],9)


def main():
    data=pd.read_csv(ROOT/"rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv")
    lomo=pd.read_csv(FINAL/"ml/final_leave_one_module_out_metrics.csv")
    priority=pd.read_csv(FINAL/"prioritisation/prioritisation_evaluation_summary.csv")
    if len(data)!=216: raise RuntimeError(f"Expected 216 measured records, got {len(data)}")
    mlfig=make_diagrams()
    doc=b.Document(); b.configure_document(doc)
    # The WILP guide specifies double-spaced thesis pages. A 12-point body
    # keeps the long technical report readable without artificial blank pages.
    normal=doc.styles["Normal"]
    normal.font.size=b.Pt(12)
    normal.paragraph_format.line_spacing=2.0
    start=len(doc.paragraphs); b.add_cover(doc); compact_front_matter(doc,start,1.0)
    start=len(doc.paragraphs); b.add_title_page(doc); compact_front_matter(doc,start,1.0)
    start=len(doc.paragraphs); b.add_front_matter(doc); compact_front_matter(doc,start,1.15)
    add_extended_contents(doc)
    chapter1(doc); b.page_break(doc)
    chapter2(doc); b.page_break(doc)
    chapter3(doc); b.page_break(doc)
    chapter4(doc,mlfig); b.page_break(doc)
    chapter5(doc); b.page_break(doc)
    chapter6(doc); b.page_break(doc)
    chapter7(doc); b.page_break(doc)
    chapter8(doc,mlfig); b.page_break(doc)
    chapter9(doc); b.page_break(doc)
    chapter10(doc,data,lomo,priority); b.page_break(doc)
    chapter11(doc); add_references(doc); add_appendices(doc)
    doc.save(OUT); print(OUT)

if __name__=="__main__": main()
