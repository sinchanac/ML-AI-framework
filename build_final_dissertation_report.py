"""Build the WILP-style final dissertation report from measured project evidence.

The report is deliberately explicit about the boundary between a controlled
research prototype and an ISO 26262 certification argument.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "rtl_cad" / "docs"
FINAL = ROOT / "rtl_cad" / "results" / "final"
OUT = DOCS / "Final_Dissertation_Report.docx"
ASSETS = DOCS / "_final_report_assets"

TITLE = (
    "AN INTEGRATED AI AND MACHINE LEARNING FRAMEWORK FOR GRAPH BASED SAFETY "
    "ANALYSIS FAILURE PROPAGATION AND SAFETY MECHANISM RECOMMENDATION IN "
    "ISO 26262 ALIGNED AUTOMOTIVE SOCS"
)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_border(cell, color="D9E2F3") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = "w:" + edge
        el = borders.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            borders.append(el)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "6")
        el.set(qn("w:color"), color)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_cell_margins(cell, top=85, start=105, bottom=85, end=105) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn("w:" + m))
        if node is None:
            node = OxmlElement("w:" + m)
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_width(cell, width_inches: float) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(width_inches * 1440)))
    tc_w.set(qn("w:type"), "dxa")


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


def keep_with_next(paragraph) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    el = OxmlElement("w:keepNext")
    ppr.append(el)


def no_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    tr_pr.append(el)


def configure_document(doc: Document) -> None:
    sec = doc.sections[0]
    sec.page_width = Inches(9)
    sec.page_height = Inches(11)
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
    sec.header_distance = Inches(0.45)
    sec.footer_distance = Inches(0.45)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    normal.font.size = Pt(11)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)

    for name, size in (("Title", 18), ("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        st._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
        st.font.size = Pt(size)
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.font.bold = True
        st.paragraph_format.space_before = Pt(12 if name != "Title" else 0)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.keep_with_next = True

    caption = doc.styles["Caption"]
    caption.font.name = "Times New Roman"
    caption.font.size = Pt(9)
    caption.font.italic = True
    caption.font.color.rgb = RGBColor(0, 0, 0)
    caption.paragraph_format.space_before = Pt(3)
    caption.paragraph_format.space_after = Pt(10)

    for section in doc.sections:
        h = section.header.paragraphs[0]
        h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = h.add_run("Final Dissertation Report  |  AI and ML Framework for RTL Safety Analysis")
        r.font.name = "Times New Roman"; r.font.size = Pt(8); r.font.color.rgb = RGBColor(0,0,0)
        f = section.footer.paragraphs[0]
        f.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = f.add_run("Page ")
        r.font.name = "Times New Roman"; r.font.size = Pt(9)
        add_page_number(f)


def p(doc: Document, text="", style=None, align=None, bold_lead=None) -> None:
    para = doc.add_paragraph(style=style)
    if align is not None: para.alignment = align
    if bold_lead and text.startswith(bold_lead):
        r = para.add_run(bold_lead); r.bold = True
        para.add_run(text[len(bold_lead):])
    else:
        para.add_run(text)
    return para


def heading(doc, text, level=1):
    para = doc.add_paragraph(text, style=f"Heading {level}")
    keep_with_next(para)
    return para


def caption(doc, text):
    q = doc.add_paragraph(text, style="Caption")
    q.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table(doc, headers, rows, widths=None, font=9):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.style = "Table Grid"
    tbl.autofit = False
    hdr = tbl.rows[0]
    set_repeat_table_header(hdr)
    for j, h in enumerate(headers):
        cell = hdr.cells[j]
        if widths: set_width(cell, widths[j])
        set_cell_shading(cell, "1F4E78")
        set_cell_border(cell)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        pp = cell.paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = pp.add_run(str(h)); rr.bold = True; rr.font.color.rgb = RGBColor(255,255,255); rr.font.size = Pt(font)
    for i, row in enumerate(rows):
        tr = tbl.add_row()
        no_split(tr)
        for j, value in enumerate(row):
            cell = tr.cells[j]
            if widths: set_width(cell, widths[j])
            set_cell_border(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if i % 2 == 1: set_cell_shading(cell, "EAF2F8")
            pp = cell.paragraphs[0]
            pp.alignment = WD_ALIGN_PARAGRAPH.CENTER if j == 0 and len(str(value)) < 14 else WD_ALIGN_PARAGRAPH.LEFT
            rr = pp.add_run(str(value)); rr.font.size = Pt(font)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return tbl


def figure(doc, image_path: Path, title: str, width=6.4):
    para = doc.add_paragraph(); para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.add_run().add_picture(str(image_path), width=Inches(width))
    caption(doc, title)


def page_break(doc):
    doc.add_page_break()


def make_ml_architecture(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas = Image.new("RGB", (2200, 1220), "white")
    draw = ImageDraw.Draw(canvas)
    try:
        title_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 46)
        body_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 28)
        small_font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 21)
    except OSError:
        title_font = body_font = small_font = ImageFont.load_default()
    boxes = [
        (70, 330, 500, 220, "Open-source RTL\nOpenTitan + Ibex\n6 selected targets", "#D9EAF7"),
        (70, 720, 500, 220, "Controlled Verilator\nfault campaign\n216 measured records", "#D9EAD3"),
        (750, 330, 550, 220, "Features\nRTL lexical complexity\nTopology and propagation", "#FCE5CD"),
        (750, 720, 550, 220, "Evidence labels\nalert/reset/depth\ncoverage and impact class", "#FFF2CC"),
        (1510, 330, 570, 220, "Random Forest models\nimpact classification\ncoverage regression", "#D9D2E9"),
        (1510, 720, 570, 220, "Analysis queue\nML + graph + criticality\npriority score", "#CFE2F3"),
        (1510, 1010, 570, 170, "Guardrailed LLM copilot\napproved taxonomy only\nhuman review required", "#EAD1DC"),
    ]
    for x,y,w,h,t,c in boxes:
        draw.rounded_rectangle((x,y,x+w,y+h), radius=24, fill=c, outline="#1F4E78", width=5)
        lines=t.split("\n")
        line_heights=[draw.textbbox((0,0), line, font=body_font)[3] for line in lines]
        total=sum(line_heights)+12*(len(lines)-1); yy=y+(h-total)//2
        for line,lh in zip(lines,line_heights):
            bb=draw.textbbox((0,0),line,font=body_font); xx=x+(w-(bb[2]-bb[0]))//2
            draw.text((xx,yy),line,font=body_font,fill="#17365D"); yy+=lh+12
    for x1,y1,x2,y2 in [(570,440,750,440),(570,830,750,830),(1300,440,1510,440),(1300,830,1510,830),(1795,940,1795,1010)]:
        draw.line((x1,y1,x2,y2),fill="#1F4E78",width=7)
        draw.polygon([(x2,y2),(x2-22,y2-14),(x2-22,y2+14)],fill="#1F4E78")
    title="Evidence-grounded AI and ML workflow"; bb=draw.textbbox((0,0),title,font=title_font)
    draw.text(((2200-(bb[2]-bb[0]))//2,60),title,font=title_font,fill="#17365D")
    scope="Scope: research triage; not an ISO 26262 certification or autonomous safety decision"; bb=draw.textbbox((0,0),scope,font=small_font)
    draw.text(((2200-(bb[2]-bb[0]))//2,1190),scope,font=small_font,fill="#7F0000")
    canvas.save(path)


def add_cover(doc):
    for _ in range(3): p(doc, "")
    p(doc, "A REPORT", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "ON", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, TITLE, style="Title", align=WD_ALIGN_PARAGRAPH.CENTER)
    for _ in range(3): p(doc, "")
    p(doc, "BY", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Sinchana Shabale", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "ID No.: 2024HT08678", align=WD_ALIGN_PARAGRAPH.CENTER)
    for _ in range(3): p(doc, "")
    p(doc, "Prepared in partial fulfilment of the requirements for the WILP Dissertation", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Organisation and location: __________________________________________", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "BIRLA INSTITUTE OF TECHNOLOGY AND SCIENCE PILANI", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "November 2026", align=WD_ALIGN_PARAGRAPH.CENTER)
    page_break(doc)


def add_title_page(doc):
    p(doc, "A REPORT", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "ON", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, TITLE, style="Title", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "BY", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Sinchana Shabale  |  ID No.: 2024HT08678  |  Discipline: M.Tech VLSI Design and Microelectronics", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Prepared in partial fulfilment of the WILP Dissertation Course", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Course number: ____________________", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Organisation and location: __________________________________________", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "BIRLA INSTITUTE OF TECHNOLOGY AND SCIENCE PILANI", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "November 2026", align=WD_ALIGN_PARAGRAPH.CENTER)
    page_break(doc)


def add_front_matter(doc):
    heading(doc, "Declaration", 1)
    p(doc, "I declare that this report presents my project work on a controlled, open-source RTL research prototype. The report distinguishes measured results from interpretations and planned extensions. Open-source RTL, simulator outputs and cited publications are acknowledged in the references. This report does not claim ISO 26262 certification, production readiness or an independent safety case for OpenTitan, Ibex or any automotive product.")
    p(doc, "Signature of student: __________________________    Date: __________________", align=WD_ALIGN_PARAGRAPH.LEFT)
    page_break(doc)
    heading(doc, "Acknowledgements", 1)
    p(doc, "I thank my faculty mentor, project supervisor and colleagues for their guidance during problem formulation, review of the technical direction and discussion of functional-safety concepts. I acknowledge the maintainers of OpenTitan, Ibex, Verilator, Python scientific software and the open-source tools used to make the controlled experiments reproducible. Specific organisation and mentor acknowledgements may be inserted by the candidate before submission.")
    page_break(doc)
    heading(doc, "Abstract Sheet", 1)
    p(doc, "Organisation: __________________________________________   Location: __________________________________________")
    p(doc, "Duration: __________________   Date of start: __________________   Date of submission: __________________")
    p(doc, "Title of the project: " + TITLE)
    p(doc, "ID No. and name of student: 2024HT08678, Sinchana Shabale")
    p(doc, "Supervisor and additional examiner: __________________________________________")
    p(doc, "Faculty mentor: __________________________________________")
    p(doc, "Key words: RTL fault injection, Verilator, Random Forest, safety graph, failure propagation, safety mechanism recommendation, OpenTitan, Ibex, ISO 26262 aligned research.")
    p(doc, "Project area: VLSI design, CAD for IC design, machine learning for hardware assurance.")
    p(doc, "Abstract", style="Heading 2")
    p(doc, "This dissertation develops an evidence-grounded research workflow for prioritising RTL safety-analysis activities in a conceptual automotive SoC context. Six selected open-source SystemVerilog targets from OpenTitan and Ibex are exercised using a controlled Verilator campaign. The campaign records 216 measured fault scenarios, each with a waveform, coverage artefact and alert, reset and propagation observables. A declared bottom-up safety graph connects timing, memory, compute and alert functions to a conceptual safe-state endpoint; it is not represented as an extracted full-SoC netlist. Static RTL and graph features are combined with measured labels to train Random Forest classifiers and regressors using leave-one-module-out validation. The resulting out-of-fold risk estimate is combined with criticality, connectivity, propagation reach and analysis complexity to rank safety-analysis activities. A constrained LLM copilot can explain the evidence packet and select only approved candidate mechanisms, while a guardrail requires human review. The measured corpus is small and high-impact-heavy, so conclusions are limited to controlled research triage. The work demonstrates a reproducible bridge from RTL simulation evidence to explainable ML-assisted analysis, rather than a safety certification result.")
    page_break(doc)


def add_contents(doc):
    heading(doc, "Table of Contents", 1)
    rows = [
        ["Front matter", "Cover, title page, declaration, acknowledgements and abstract sheet"],
        ["1", "Introduction and research context"], ["2", "Background and related technology"],
        ["3", "Problem formulation objectives and scope"], ["4", "Proposed architecture and interfaces"],
        ["5", "Implementation methodology and execution"], ["6", "Results and analysis"],
        ["7", "Conclusion limitations and future work"], ["References", "Cited standards, repositories, tools and publications"],
        ["Appendices", "Reproduction commands, evidence inventory, fault taxonomy and glossary"],
    ]
    add_table(doc, ["Section", "Contents"], rows, [1.1, 5.9], 9)
    heading(doc, "List of Figures", 1)
    figs = [
        ["Figure 4.1", "Controlled bottom-up safety research architecture"],
        ["Figure 4.2", "Evidence-grounded AI and ML workflow"],
        ["Figure 5.1", "Composition of the measured cross-design campaign"],
        ["Figure 6.1", "Safety-analysis priority queue produced from graph and ML evidence"],
        ["Figure 6.2", "Evaluation of graph and ML prioritisation methods"],
    ]
    add_table(doc, ["Figure", "Title"], figs, [1.25, 5.75], 9)
    heading(doc, "List of Tables", 1)
    tabs = [["Table 3.1", "Research objectives and success evidence"], ["Table 4.1", "RTL targets and controlled interfaces"], ["Table 5.1", "Toolchain"], ["Table 5.2", "Fault campaign and labels"], ["Table 6.1", "Held-out ML evaluation"], ["Table 6.2", "Prioritisation metrics"], ["Table 7.1", "Limitations and corrective future work"]]
    add_table(doc, ["Table", "Title"], tabs, [1.25, 5.75], 9)
    page_break(doc)


def add_chapter1(doc):
    heading(doc, "1 Introduction and Research Context", 1)
    heading(doc, "1.1 Motivation", 2)
    p(doc, "Modern automotive SoCs integrate compute, memory, timing and safety-management functions. Their RTL hierarchy and verification space make exhaustive manual safety-analysis planning costly. A practical research question is whether simulation evidence, static structural information and a clearly declared propagation model can be combined to decide which fault scenarios deserve review first. The objective is prioritisation of analysis effort, not replacement of engineering judgement or ISO 26262 work products.")
    heading(doc, "1.2 Problem statement", 2)
    p(doc, "RTL simulations generate many individual artefacts: testbench logs, coverage summaries and waveforms. Without a common data contract, those artefacts are difficult to compare across IP blocks. Further, a local fault observation does not by itself explain its conceptual path to a safety reaction. This project defines a reproducible, controlled workflow that attaches structural features, propagation annotations, impact labels and candidate mechanism recommendations to each experiment.")
    heading(doc, "1.3 Contributions", 2)
    for text in [
        "A six-target, 216-record measured RTL fault corpus built from selected OpenTitan and Ibex SystemVerilog modules.",
        "A declared controlled safety graph that expresses a bottom-up source-to-monitor-to-alert-to-safe-state hypothesis and exposes graph features to the analysis layer.",
        "A leave-one-module-out Random Forest protocol for impact classification and coverage regression, avoiding train/test mixing within an RTL target.",
        "An activity-ranking method that combines held-out ML risk with criticality, graph connectivity, propagation impact and analysis complexity.",
        "A bounded safety-mechanism recommendation interface with an approved taxonomy, output validation and mandatory human review.",
    ]:
        p(doc, "• " + text)
    heading(doc, "1.4 Report organisation", 2)
    p(doc, "Chapters 2 and 3 establish the technical background, problem formulation and scope. Chapters 4 and 5 describe the architecture, RTL interfaces and execution workflow. Chapter 6 reports measured evidence and interprets the ML and prioritisation results. Chapter 7 gives conclusions, limitations and a defensible route to a larger dissertation evaluation.")
    # Do not force a nearly blank end page; the next chapter naturally follows.


def add_chapter2(doc):
    heading(doc, "2 Background and Related Technology", 1)
    heading(doc, "2.1 Functional-safety analysis context", 2)
    p(doc, "ISO 26262 provides a lifecycle-oriented vocabulary for automotive functional safety. This report uses terms such as fault, failure propagation, safety mechanism, ASIL, diagnostic coverage and safe state as analysis concepts. It does not demonstrate the complete lifecycle evidence, hardware architectural metrics, independence, confirmation measures or production configuration control required for certification. The phrase ISO 26262 aligned therefore means that the research workflow is framed using the standard's safety-analysis intent.")
    heading(doc, "2.2 RTL and controlled fault injection", 2)
    p(doc, "Register-transfer-level code describes synchronous hardware before synthesis. In this work the upstream RTL remains unmodified. A testbench-side controlled injection changes a boundary stimulus, compares expected and observed behaviour, and records monitor observations. The scenario is a transparent experimental abstraction: it is not a physical defect model, a silicon fault-injection campaign or a statement about the production safety mechanisms contained in the upstream projects.")
    heading(doc, "2.3 Graph based safety analysis", 2)
    p(doc, "A graph represents selected blocks as nodes and declared functional relations as directed edges. Node features include source size and lexical RTL constructs; graph features include in-degree, out-degree, safe-state distance and propagation reach. The graph makes the assumed route from a source fault to a conceptual safety reaction inspectable. The graph is deliberately distinct from an elaborated netlist: it does not claim to recover all signal connectivity of OpenTitan or Ibex.")
    heading(doc, "2.4 Machine learning rationale", 2)
    p(doc, "Random Forest models are suitable for small, mixed and non-linear tabular datasets because they provide stable feature importance estimates and do not require a large deep-learning corpus. The classifier estimates a discrete measured impact class; the regressor estimates coverage. The model is evaluated with one complete module held out at a time, which is stricter than randomly splitting different seeds of the same module between training and test sets. A graph neural network is a future comparator, not an implemented claim in this report.")
    heading(doc, "2.5 LLM copilot role", 2)
    p(doc, "The LLM component is an explanation and controlled-recommendation interface. It does not calculate the numerical risk score and it does not execute RTL. It receives a structured evidence packet from the deterministic pipeline, may select only a mechanism ID from the supplied taxonomy, and must include a human-review statement. A guardrail rejects malformed or out-of-scope output. This design preserves traceability and prevents a language model from being portrayed as an autonomous safety decision maker.")
    # Do not force a nearly blank end page; the next chapter naturally follows.


def add_chapter3(doc):
    heading(doc, "3 Problem Formulation Objectives and Scope", 1)
    p(doc, "The project is formulated as a controlled evidence-flow problem. For each fault scenario, the workflow must create a reproducible experiment record, observe defined boundary-level effects, attach structural and graph features, produce an out-of-fold ML estimate and rank the scenario for analysis. The output is a research triage queue and candidate review action, not a certified safety mechanism implementation.")
    rows = [
        ["O1", "Create a reproducible RTL evidence corpus", "216 measured JSON/CSV records with VCD and coverage paths"],
        ["O2", "Model bottom-up failure propagation", "Declared source-to-alert-to-safe-state graph and propagated observables"],
        ["O3", "Learn from measured evidence", "LOMO Random Forest classifier/regressor metrics"],
        ["O4", "Rank analysis work", "Queue using ML, graph, criticality and complexity evidence"],
        ["O5", "Recommend bounded next actions", "Taxonomy-limited candidates with human review guardrail"],
    ]
    add_table(doc, ["Objective", "Intent", "Evidence"], rows, [0.7, 2.8, 3.5], 9)
    caption(doc, "Table 3.1 Research objectives and the evidence used to assess them")
    heading(doc, "3.1 Research questions", 2)
    p(doc, "RQ1: Can controlled RTL simulation evidence be normalised across safety-relevant IP and CPU targets? RQ2: Does a declared propagation graph add interpretable context to local simulation outcomes? RQ3: What held-out performance is obtained when the model is asked to predict a module not used for training? RQ4: Can graph and ML evidence be combined to prioritise review activities without overstating the small corpus? RQ5: Can an LLM be constrained to explain and propose only approved, human-reviewed candidate mechanisms?")
    heading(doc, "3.2 Scope boundary", 2)
    p(doc, "Included: selected source-level RTL, harness-defined fault scenarios, Verilator simulation, LCOV coverage, VCD waveforms, a declared safety graph, supervised tabular ML, queue evaluation and bounded LLM drafting. Excluded: an extracted chip-level netlist, fault injection into manufactured silicon, formal ISO 26262 work products, FMEDA/SPFM/LFM calculation, ASIL allocation, safety certification, and autonomous design modification.")
    heading(doc, "3.3 Ethical and technical credibility", 2)
    p(doc, "All numerical findings are derived from files generated by the controlled campaign. The report retains adverse findings: the label distribution is high-impact-heavy and the combined priority score does not outperform ML-only ranking at every K. These observations motivate calibration work rather than selective reporting.")
    page_break(doc)


def add_chapter4(doc, ml_fig):
    heading(doc, "4 Proposed Architecture and Interfaces", 1)
    p(doc, "The architecture has four layers: upstream RTL and controlled harnesses; measured artefacts and a common dataset; graph and ML analytics; and a guarded recommendation interface. The controlled graph provides an interpretable architectural bridge between a local fault scenario and a conceptual safe-state endpoint.")
    figure(doc, FINAL / "figures" / "bottom_up_safety_architecture.png", "Figure 4.1 Controlled bottom-up safety research architecture. Solid paths are declared research mappings; this is not an extracted full-SoC netlist.")
    figure(doc, ml_fig, "Figure 4.2 Evidence-grounded AI and ML workflow. Numeric prediction is performed by the Random Forest workflow; the LLM is a constrained explanation and recommendation layer.")
    heading(doc, "4.1 RTL targets and interfaces", 2)
    rows = [
        ["aon_timer", "OpenTitan", "Timing", "Timeout/reset timing", "alert observable"],
        ["sram_ctrl", "OpenTitan", "Memory integrity", "Data/integrity bit corruption", "alert observable"],
        ["alert_handler", "OpenTitan", "Safety aggregation", "Pulse/escalation/ack timing", "reset or safe state"],
        ["ibex_alu", "Ibex", "Compute datapath", "Operand/operator/result corruption", "controlled monitor alert"],
        ["ibex_load_store_unit", "Ibex", "Memory access", "Load data/bus error/stall", "controlled monitor alert"],
        ["ibex_cs_registers", "Ibex", "Control path", "CSR/exception/interrupt timing", "controlled monitor alert"],
    ]
    add_table(doc, ["Target", "Family", "Role", "Controlled scenario family", "Observed boundary"], rows, [1.3, .85, 1.1, 2.35, 1.4], 8.5)
    caption(doc, "Table 4.1 Selected RTL targets and controlled testbench interfaces")
    heading(doc, "4.2 Interface contract", 2)
    p(doc, "Each run produces a provenance-aware measurement record. Inputs include target, fault type, seed-derived injection parameters and source identity. Outputs include line/toggle coverage, alert_seen, reset_seen, propagation_depth, simulation time, VCD path and coverage path. The common schema also stores source-level complexity features and graph annotations. This contract allows the analytics code to consume evidence without invoking the simulator again.")
    page_break(doc)


def add_chapter5(doc):
    heading(doc, "5 Implementation Methodology and Execution", 1)
    heading(doc, "5.1 Technology stack", 2)
    rows = [
        ["SystemVerilog", "RTL and controlled testbench description"],
        ["OpenTitan and Ibex", "Open-source RTL source corpus; not claimed automotive certified"],
        ["Verilator and verilator_coverage", "Compiled RTL simulation, VCD and LCOV coverage"],
        ["Python, pandas and NetworkX", "Dataset assembly, graph annotation and reproducibility scripts"],
        ["scikit-learn", "Random Forest classification, regression and leave-one-module-out validation"],
        ["Matplotlib", "Evidence figures and prioritisation plots"],
        ["Ollama llama3.2 (optional)", "Local LLM provider for guarded explanation drafts"],
        ["VS Code and Git", "Source control, terminal execution and review"],
    ]
    add_table(doc, ["Technology", "Purpose in this project"], rows, [2.15, 4.85], 9)
    caption(doc, "Table 5.1 Toolchain and purpose")
    heading(doc, "5.2 Experimental sequence", 2)
    for step in [
        "Select upstream RTL sources and extract source-level structural features. The extraction is lexical/source-level, not an elaborated netlist parser.",
        "Declare the controlled safety graph and its source-to-safe-state mappings. Calculate graph degree, reach and distance features.",
        "Build 36 experiments per target: three fault scenarios multiplied by 12 deterministic seed profiles. A seed selects reproducible injection parameters such as cycle, duration, magnitude and bit position; it is not a statistical replication by itself.",
        "Compile and run the relevant Verilator testbench. Store raw measurement JSON, waveform VCD and LCOV coverage information for each completed run.",
        "Ingest only completed measurements. Derive an impact class from observed reset, alert and propagation-depth policy: high when reset is seen or depth is at least 2; medium when alert is seen; otherwise low.",
        "Train and evaluate Random Forest models with LeaveOneGroupOut using the RTL module as the held-out group. Persist out-of-fold predictions so downstream ranking does not use an in-sample estimate.",
        "Aggregate fault-group evidence into an activity queue and apply candidate safety-mechanism taxonomy rules. The optional LLM sees this packet only after the numerical workflow completes.",
    ]:
        p(doc, "• " + step)
    figure(doc, FINAL / "figures" / "cross_design_campaign_composition.png", "Figure 5.1 Measured campaign composition: 216 completed experiments across six selected targets.")
    heading(doc, "5.3 Campaign and label policy", 2)
    rows = [
        ["Records", "216 completed simulations; 36 per target"],
        ["Fault groups", "18 target/fault groups; 12 deterministic profiles each"],
        ["Evidence", "Raw JSON, VCD waveform, coverage file, processed CSV"],
        ["High impact", "reset_seen is true or measured propagation depth is at least 2"],
        ["Medium impact", "alert_seen is true when high rule is not met"],
        ["Low impact", "neither alert nor reset is observed"],
    ]
    add_table(doc, ["Item", "Definition"], rows, [1.75, 5.25], 9)
    caption(doc, "Table 5.2 Measurement and derived-label policy")
    heading(doc, "5.4 Execution commands", 2)
    p(doc, "The complete reproducibility commands and file paths are retained in Appendix A. The normal execution path is: activate the conda environment, enter the project directory, expose Homebrew Verilator on PATH, run the make target for evidence, execute tests, generate figures and optionally run the local copilot. The analysis scripts do not invent labels when completed measurements are missing.")
    page_break(doc)


def add_chapter6(doc, dataset, lomo, priority):
    heading(doc, "6 Results and Analysis", 1)
    heading(doc, "6.1 Completed measurement evidence", 2)
    counts = dataset.groupby(["design_family", "module"]).size().reset_index(name="records")
    class_counts = dataset["fault_impact_class"].value_counts()
    rows = [[r.design_family, r.module, int(r.records)] for r in counts.itertuples(index=False)]
    rows.append(["Total", "Six selected targets", int(len(dataset))])
    add_table(doc, ["Design family", "Target", "Completed records"], rows, [1.5, 3.4, 1.5], 9)
    caption(doc, "Table 6.1 Completed measurement corpus")
    p(doc, f"The processed dataset contains {len(dataset)} measured records. The observed impact distribution is {int(class_counts.get('high',0))} high, {int(class_counts.get('medium',0))} medium and {int(class_counts.get('low',0))} low. This imbalance is a substantive limitation: it reflects a fault-focused campaign and explains why precision-only comparisons to a random order can be misleading.")
    means = dataset.groupby("module").agg(coverage=("line_coverage","mean"), propagation=("propagation_depth","mean"))
    rows = [[m, f"{v.coverage:.2f}%", f"{v.propagation:.2f}"] for m,v in means.iterrows()]
    add_table(doc, ["Target", "Mean line coverage", "Mean measured propagation depth"], rows, [2.6, 2.05, 2.35], 9)
    caption(doc, "Table 6.2 Per-target campaign observations. Coverage is a harness/simulation measurement, not a hardware diagnostic-coverage claim.")
    heading(doc, "6.2 Held-out machine-learning evaluation", 2)
    p(doc, "The classifier predicts the derived impact class and the regressor predicts line coverage from structural, graph and campaign features. The LeaveOneGroupOut protocol holds out all 36 rows of one module per fold. This avoids a favourable result caused by seed-related records from the same RTL module appearing in both training and testing.")
    rows = [[r.held_out_module, int(r.rows), f"{r.macro_f1:.3f}", f"{r.coverage_mae_pp:.2f}"] for r in lomo.itertuples(index=False)]
    rows.append(["Mean across folds", int(lomo.rows.mean()), f"{lomo.macro_f1.mean():.3f}", f"{lomo.coverage_mae_pp.mean():.2f}"])
    add_table(doc, ["Held-out module", "Rows", "Macro F1", "Coverage MAE percentage points"], rows, [2.35, .65, 1.1, 2.9], 8.5)
    caption(doc, "Table 6.3 Leave-one-module-out performance. The mean is descriptive across six folds, not a population generalisation claim.")
    p(doc, "Macro F1 varies from 0.455 to 0.826 and coverage MAE varies from 1.34 to 14.13 percentage points. The variation is important evidence: the model behaves differently for different withheld RTL targets. The project therefore uses out-of-fold prediction as one ranking input rather than claiming a universally accurate predictor.")
    heading(doc, "6.3 Graph-based prioritisation", 2)
    p(doc, "The activity priority score is a weighted combination: 0.25 criticality + 0.20 connectivity + 0.20 propagation impact + 0.15 analysis complexity + 0.20 out-of-fold ML impact. The calculation produces a review order, not a severity classification. Graph terms identify conceptual exposure and route length; the ML term adds an evidence-derived risk estimate; the remaining terms preserve engineering priorities and effort.")
    figure(doc, FINAL / "figures" / "ai_safety_analysis_priority_queue.png", "Figure 6.1 Evidence-backed queue. Rank is an analysis-order recommendation derived from the declared graph and out-of-fold ML evidence.")
    heading(doc, "6.4 Ranking comparison", 2)
    p(doc, "The evaluation compares the combined score, graph-only, ML-only and 200 deterministic random orderings. At K=50, ML-only has Precision@50 = 0.900 and NDCG@50 = 0.913 compared with random Precision@50 = 0.879 and NDCG@50 = 0.877. The combined score has Precision@50 = 0.760 and NDCG@50 = 0.668; it therefore requires calibration. The high baseline for random precision follows directly from the high-impact-heavy label distribution, not from ranking quality.")
    rows = []
    for method in ["combined", "graph_only", "ml_only", "random"]:
        for r in priority[(priority.method==method) & (priority.k==50)].itertuples(index=False):
            rows.append([method.replace("_"," "), int(r.k), f"{r.precision_at_k:.3f}", f"{r.recall_at_k:.3f}", f"{r.ndcg_at_k:.3f}", f"{r.runs_to_first_high:.2f}"])
    add_table(doc, ["Method", "K", "Precision at K", "Recall at K", "NDCG at K", "Runs to first high"], rows, [1.3,.55,1.25,1.2,1.15,1.55], 8.5)
    caption(doc, "Table 6.4 Ranking comparison at K=50. Random is an average over 200 deterministic trials.")
    figure(doc, FINAL / "figures" / "prioritisation_evaluation.png", "Figure 6.2 Prioritisation evaluation. The plot exposes both useful ML-only signal and the need to calibrate the combined score.")
    heading(doc, "6.5 Candidate mechanisms and guarded LLM drafts", 2)
    p(doc, "Candidate mechanisms are chosen by a deterministic taxonomy based on target role and fault family: watchdog/timeout monitoring for progress faults, integrity monitoring for memory/bus faults, control-flow or state monitoring for CSR/exception faults, and alert-integrity/safe-state review for escalation paths. The candidates are recommendations for engineering review, not implementation proofs. The local LLM demonstration is intentionally guarded: the LLM must return allowed identifiers and preserve the mandatory scope statement. Outputs that alter the required scope are rejected, demonstrating that the guardrail checks the interface rather than trusting fluent text.")
    page_break(doc)


def add_chapter7(doc):
    heading(doc, "7 Conclusion Limitations and Future Work", 1)
    heading(doc, "7.1 Conclusion", 2)
    p(doc, "This dissertation demonstrates an integrated research workflow linking open-source RTL, controlled fault simulation, propagation annotation, graph features, supervised ML, prioritisation and bounded language-model assistance. The core contribution is not a claim that an AI model certifies a chip. It is the reproducible evidence chain: every analytics record can be traced to a completed campaign measurement and its accompanying waveform and coverage artefact.")
    heading(doc, "7.2 Current limitations", 2)
    rows = [
        ["Small corpus", "216 records and six selected modules limit statistical power", "Expand to independent design families and more controlled scenario types"],
        ["Label imbalance", "190 of 216 records are high impact", "Add no-effect and low-impact controls; report class-balanced metrics"],
        ["Declared graph", "Graph is a research abstraction, not full SoC extraction", "Build elaborated netlist or connectivity-derived graphs"],
        ["Harness boundary", "Injection models are testbench-side abstractions", "Add formal mutation models and compare to fault injection tools"],
        ["LLM scope", "Text generation may be inconsistent", "Use schema validation, retrieval of approved artefacts and human approval"],
        ["Functional safety", "No certification evidence is claimed", "Develop HARA, technical safety concept, FMEDA and verification work products with qualified process"],
    ]
    add_table(doc, ["Limitation", "Why it matters", "Future correction"], rows, [1.25, 2.7, 3.05], 8.5)
    caption(doc, "Table 7.1 Limitations retained for technical credibility")
    heading(doc, "7.3 Final dissertation extension", 2)
    p(doc, "The credible next evaluation is not merely adding more plots. It is a balanced, independent design-family study: train on one family and test on another, compare static-feature Random Forest, graph-feature Random Forest and a graph neural network, and assess Precision@K, Recall@K, NDCG, calibration and false-negative risk under an explicitly balanced fault/no-effect corpus. A future safety case should keep the AI output as decision support and retain human ownership of safety goals, assumptions and verification acceptance.")
    heading(doc, "7.4 Recommendations for viva demonstration", 2)
    p(doc, "During a demonstration, show one completed record, its VCD/coverage file, its row in the processed dataset, the held-out ML metric table, and the priority queue entry. Explain the difference between measured observables, derived labels, ML predictions and a candidate recommendation. This chain is stronger evidence than presenting only a chart.")
    page_break(doc)


def add_references(doc):
    heading(doc, "References", 1)
    refs = [
        "[1] ISO, ISO 26262 Road vehicles Functional safety, 2nd ed., 2018. Referenced for functional-safety terminology and lifecycle context.",
        "[2] lowRISC, OpenTitan open source silicon root of trust, source repository, https://github.com/lowRISC/opentitan, accessed November 2026.",
        "[3] lowRISC, Ibex RISC V core, source repository, https://github.com/lowRISC/ibex, accessed November 2026.",
        "[4] W. Snyder et al., Verilator, open-source SystemVerilog simulator and lint system, https://www.veripool.org/verilator/, accessed November 2026.",
        "[5] L. Breiman, Random Forests, Machine Learning, vol. 45, pp. 5–32, 2001.",
        "[6] F. Pedregosa et al., Scikit-learn Machine Learning in Python, Journal of Machine Learning Research, vol. 12, pp. 2825–2830, 2011.",
        "[7] A. Hagberg, D. Schult and P. Swart, Exploring Network Structure, Dynamics, and Function using NetworkX, Proceedings of SciPy, 2008.",
        "[8] OpenAI, Python API Reference, Responses API, https://developers.openai.com/api/reference/python, accessed November 2026. Used only as a reference for the optional provider interface.",
    ]
    for r in refs: p(doc, r)
    page_break(doc)


def add_glossary(doc):
    heading(doc, "Glossary", 1)
    rows = [
        ["ASIL", "Automotive Safety Integrity Level; used here as ISO 26262 terminology, not assigned by this study."],
        ["Coverage", "Line/toggle measurement generated by the controlled Verilator harness; not diagnostic coverage."],
        ["Fault impact class", "Derived high/medium/low label from the project policy using measured alert/reset/depth observables."],
        ["LOMO / LOGO", "Leave-one-module/group-out validation where all records of one target are withheld."],
        ["NDCG", "Normalized discounted cumulative gain; measures whether high relevance appears earlier in a ranked list."],
        ["Propagation depth", "Project-defined count of observed/annotated progression toward the controlled safety reaction."],
        ["Safety mechanism", "A proposed detection or reaction approach; a candidate here, not a certified implementation."],
        ["VCD", "Value Change Dump waveform file recording signal transitions from a simulation."],
    ]
    add_table(doc, ["Term", "Meaning in this report"], rows, [1.65, 5.35], 9)
    page_break(doc)


def add_appendices(doc):
    heading(doc, "Appendix A Reproduction Commands", 1)
    p(doc, "Run from a VS Code terminal after the local dependencies are installed. The commands are presented as an execution record; no command is a claim of certification.")
    commands = [
        "conda activate myproject_mtech",
        "cd /Users/sinchanac/Documents/myproject_mtech",
        "export PATH=\"/opt/homebrew/bin:/opt/homebrew/opt/verilator/bin:$PATH\"",
        "verilator --version",
        "verilator_coverage --version",
        "make -C rtl_cad PYTHON=\"$(which python)\" final-phase1",
        "make -C rtl_cad PYTHON=\"$(which python)\" ibex-evidence",
        "make -C rtl_cad PYTHON=\"$(which python)\" priority-evaluation",
        "python -m pytest -q",
        "python rtl_cad/scripts/safety_copilot.py --provider ollama --model llama3.2 --limit 18",
        "open rtl_cad/results/final/figures/bottom_up_safety_architecture.png",
        "open rtl_cad/results/final/figures/prioritisation_evaluation.png",
    ]
    for c in commands:
        q = p(doc, c); q.paragraph_format.left_indent = Inches(.35); q.paragraph_format.space_after = Pt(1)
        for r in q.runs: r.font.name = "Courier New"; r.font.size = Pt(9)
    heading(doc, "Appendix B Evidence Inventory", 1)
    rows = [
        ["Raw records", "rtl_cad/dataset/final/raw/final_*.json", "Per-run parameters and observations"],
        ["Processed corpus", "rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv", "216 measured rows and attached features"],
        ["Waveforms", "rtl_cad/results/final/waves/*.vcd", "Signal-level simulation evidence"],
        ["Coverage", "rtl_cad/results/final/coverage/*.info", "LCOV output from the harness"],
        ["ML metrics", "rtl_cad/results/final/ml/final_leave_one_module_out_metrics.csv", "Held-out module metrics"],
        ["Priority results", "rtl_cad/results/final/prioritisation/", "Queue and ranking-evaluation files"],
        ["LLM review", "rtl_cad/results/final/llm/", "Evidence packets, drafts and guardrail results"],
    ]
    add_table(doc, ["Evidence", "Location", "Purpose"], rows, [1.3, 3.25, 2.45], 8)
    heading(doc, "Appendix C Safety Mechanism Candidate Taxonomy", 1)
    rows = [
        ["watchdog_timeout_monitor", "aon_timer, ibex_load_store_unit", "Timeout, counter and stalled-request scenarios"],
        ["memory_integrity_monitor", "sram_ctrl, ibex_load_store_unit", "Integrity-bit, load-data and bus-error scenarios"],
        ["alert_integrity_monitor", "alert_handler", "Alert pulse, escalation and acknowledgement scenarios"],
        ["control_state_monitor", "ibex_cs_registers", "CSR corruption, exception masking and interrupt acknowledgement delay"],
        ["execution_result_monitor", "ibex_alu", "Operand/operator/result corruption scenarios"],
        ["safe_state_reaction_review", "all selected targets", "Review of the controlled reaction path after a high-impact observation"],
    ]
    add_table(doc, ["Candidate mechanism", "Applicable target", "Controlled use"], rows, [2.0, 2.0, 3.0], 8.5)
    p(doc, "Taxonomy entries are analysis candidates. The project neither implements nor certifies these mechanisms in the upstream RTL. A human reviewer must assess feasibility, independence, diagnostic assumptions and verification obligations before any design decision.")


def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    ml_fig = ASSETS / "ml_evidence_workflow.png"
    make_ml_architecture(ml_fig)
    dataset = pd.read_csv(ROOT / "rtl_cad/dataset/final/processed/combined_measured_fault_dataset.csv")
    lomo = pd.read_csv(FINAL / "ml/final_leave_one_module_out_metrics.csv")
    priority = pd.read_csv(FINAL / "prioritisation/prioritisation_evaluation_summary.csv")
    if len(dataset) != 216:
        raise RuntimeError(f"Expected 216 measured rows, found {len(dataset)}")
    doc = Document(); configure_document(doc)
    add_cover(doc); add_title_page(doc); add_front_matter(doc); add_contents(doc)
    add_chapter1(doc); add_chapter2(doc); add_chapter3(doc); add_chapter4(doc, ml_fig)
    add_chapter5(doc); add_chapter6(doc, dataset, lomo, priority); add_chapter7(doc)
    add_references(doc); add_glossary(doc); add_appendices(doc)
    doc.save(OUT)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
