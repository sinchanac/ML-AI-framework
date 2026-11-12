import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const SKILL_DIR = "/Users/sinchanac/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations";
const RUNTIME_PYTHON = "/Users/sinchanac/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3";
const PROJECT = "/Users/sinchanac/Documents/myproject_mtech";
const DOCS = path.join(PROJECT, "rtl_cad/docs");
const FIG = path.join(PROJECT, "rtl_cad/results/final/figures");
const BUILD = path.join(DOCS, ".pptx_build");
const FINAL = path.join(DOCS, "AI_ML_RTL_Safety_Final_Viva_Presentation_34_Slides.pptx");
const FINALIZER = path.join(PROJECT, ".codex-finalizer");
const { resolvePresentationFont, applyPresentationChartFont, finalizePresentation } = await import(pathToFileURL(path.join(SKILL_DIR, "container_tools/artifact_tool_utils.mjs")).href);

const font = resolvePresentationFont({ fontFamily: "Aptos" });
const C = { navy: "#102A43", blue: "#1F5F8B", teal: "#117864", amber: "#D97706", red: "#B42318", ink: "#172B4D", muted: "#52616B", pale: "#F5F8FB", line: "#C9D6E1", white: "#FFFFFF", violet: "#6750A4" };
const pres = Presentation.create({ slideSize: { width: 1280, height: 720 } });

async function bytes(file) { return new Uint8Array(await fs.readFile(file)); }
function box(slide, x, y, w, h, text, { fill="none", color=C.ink, size=22, bold=false, line="none", radius="rounded-xl", align="left" }={}) {
  const s = slide.shapes.add({ geometry: "roundRect", position: { left:x, top:y, width:w, height:h }, fill, line: { style:"solid", fill:line, width: line==="none" ? 0 : 1 }, borderRadius:radius });
  s.text = text;
  s.text.style = { typeface:font, fontSize:size, color, bold, autoFit:"shrinkText", alignment:align, verticalAlignment:"middle" };
  return s;
}
function header(slide, title, subtitle="") {
  box(slide, 56, 30, 1165, 52, title, {size:31,bold:true,color:C.navy});
  if (subtitle) box(slide, 58, 83, 1125, 24, subtitle, {size:13,color:C.muted});
  const line = slide.shapes.add({geometry:"line",position:{left:58,top:112,width:1162,height:0},line:{style:"solid",fill:C.line,width:1}});
  return line;
}
function footer(slide, n, source="Project final report and executed RTL CAD artefacts") {
  box(slide, 58, 682, 1050, 20, source, {size:10,color:C.muted});
  box(slide, 1165, 680, 56, 22, String(n).padStart(2,"0"), {size:11,color:C.muted,align:"right"});
}
async function image(slide, name, x,y,w,h, alt) { slide.images.add({blob:await bytes(path.join(FIG,name)),contentType:"image/png",alt,fit:"contain",position:{left:x,top:y,width:w,height:h}}); }
function notes(slide, text) { slide.speakerNotes.textFrame.setText(text); slide.speakerNotes.setVisible(true); }
function bullets(slide, items, x,y,w,h, size=20) {
  box(slide,x,y,w,h,items.map(v=>"• "+v).join("\n"),{size,color:C.ink});
}
function addTitle(title, subtitle, n) {
  const s=pres.slides.add();s.background.fill=C.pale;
  header(s,title,subtitle);footer(s,n);return s;
}
function connector(slide, a,b) { slide.shapes.connect(a,b,{kind:"elbow",fromSide:"right",toSide:"left",line:{style:"solid",fill:C.blue,width:2},head:{type:"triangle",width:"sm",length:"sm"}}); }

// 1 cover
{
 const s=pres.slides.add();s.background.fill="linear(135deg, #102A43 0%, #183B56 62%, #1F5F8B 100%)";
 box(s,72,90,1060,120,"AN INTEGRATED AI AND MACHINE LEARNING FRAMEWORK\nFOR GRAPH BASED SAFETY ANALYSIS",{size:36,bold:true,color:C.white});
 box(s,76,235,920,55,"Failure propagation and safety-mechanism recommendation for ISO 26262-aligned automotive SoC research",{size:23,color:"#D9EAF7"});
 box(s,76,350,740,88,"Final Dissertation Viva Presentation\nM.Tech VLSI Design and Microelectronics\nSinchana Shabale C  |  2024HT08678  |  November 2026",{size:21,color:C.white});
 box(s,76,560,840,46,"Evidence chain: selected RTL → controlled fault campaign → measured evidence → graph context → held-out ML → human-reviewed candidates",{size:17,bold:true,color:"#F6C453"});
 notes(s,"Source: Final dissertation report, pages 1-11. Opening boundary: this presentation reports a controlled research prototype aligned to ISO 26262 concepts; it does not claim ISO 26262 certification.");
}

// 2 motivation and scope
{
 const s=addTitle("Research problem and scope","Why the project needs a reproducible evidence chain",2);
 box(s,70,146,535,175,"Automotive SoC safety analysis spans many RTL blocks, fault scenarios and reaction paths. Review effort must focus first on scenarios with stronger safety relevance and propagation context.",{size:25,bold:true,color:C.navy});
 bullets(s,["The workflow ranks analysis activities. It does not replace hazard analysis, ASIL allocation, FMEDA or verification planning.","All numerical results come from declared controlled testbenches and saved campaign records.","The study uses ISO 26262 vocabulary and intent while retaining a clear research boundary."],70,355,545,210,18);
 box(s,690,150,450,350,"Research questions\n\nCan source complexity, fault profile and graph context support cross-module prediction?\n\nCan measured and annotated propagation evidence produce a traceable review order?\n\nCan AI explain permitted safety-mechanism candidates without changing numerical evidence?",{fill:C.white,line:C.line,size:22,bold:false,color:C.ink});
 notes(s,"Source: Final report pages 10-11 and 18. Explain the scope early to avoid overclaiming certification or production safety performance.");
}

// 3 architecture
{
 const s=addTitle("Integrated framework architecture","Measured evidence remains separate from derived graph and AI interpretation",3);
 await image(s,"final_execution_evidence_lineage.png",70,140,1140,500,"Execution evidence lineage from selected RTL through review decision");
 notes(s,"Source: final_execution_evidence_lineage.png and final report section 4.13. Present the chain left to right. Emphasise that raw JSON, VCD and LCOV are captured before ingestion; LLM output appears only at the last stage.");
}

// 4 corpus
{
 const s=addTitle("Open-source RTL corpus","Six selected targets cover distinct safety-relevant functional roles",4);
 const table=s.tables.add({rows:7,columns:3,left:64,top:145,width:675,height:430,values:[
  ["Target","Design family","Controlled analysis role"],
  ["aon_timer","OpenTitan","Timing and counter behaviour"],["sram_ctrl","OpenTitan","Memory integrity context"],["alert_handler","OpenTitan","Alert aggregation and reset response"],
  ["ibex_alu","Ibex","Execution-result integrity"],["ibex_load_store_unit","Ibex","Memory access and bus-error behaviour"],["ibex_cs_registers","Ibex","Control state and exception context"]
 ]});
 table.styleOptions={headerRow:true,bandedRows:true};table.borders.assign({style:"solid",fill:C.line,width:1});
 for(let c=0;c<3;c++){table.getCell(0,c).fill=C.navy;table.getCell(0,c).text.style={typeface:font,fontSize:16,bold:true,color:C.white};}
 table.cells.block({row:1,column:0,rowCount:6,columnCount:3}).assign({textStyle:{typeface:font,fontSize:15,color:C.ink},margins:{left:9,right:9,top:6,bottom:6}});
 await image(s,"cross_design_campaign_composition.png",775,155,390,330,"Measured OpenTitan and Ibex campaign composition");
 box(s,760,505,430,72,"Corpus composition\n216 completed records = 6 targets × 3 fault groups × 12 deterministic seed profiles",{size:20,bold:true,color:C.navy,align:"center"});
 notes(s,"Sources: final report chapter 3 and cross_design_campaign_composition.png. The table defines analytical roles, not certification claims. Every target contributes 36 completed campaign records.");
}

// 5 campaign and seeds
{
 const s=addTitle("Controlled fault campaign","Deterministic seed profiles diversify stimuli and preserve reproducibility",5);
 await image(s,"final_seed_sensitivity.png",60,145,700,420,"Seed profile parameters and measured response rate");
 box(s,800,165,380,80,"216 completed runs\n18 target-fault groups × 12 profiles",{fill:C.white,line:C.line,size:25,bold:true,color:C.navy,align:"center"});
 bullets(s,["A seed selects injection cycle, duration, magnitude and bit index.","Seed is excluded from the ML input feature set.","More seeds broaden controlled variation; they do not create independent physical samples."],800,300,365,200,18);
 notes(s,"Source: final_seed_sensitivity.png; report section 4.12. Explain seed correctly: it is a reproducible parameter selector, not the number of training repetitions.");
}

// 6 simulation event evidence
{
 const s=addTitle("Simulation evidence and waveform interpretation","Representative seed 1 and seed 5 event timing across all six targets",6);
 await image(s,"final_seed_1_vs_5_timing.png",55,142,820,480,"Representative seed timing event traces");
 box(s,905,165,280,275,"How to read the trace\n\nBlack: fault injection\nGreen: alert observed\nRed: reset observed\n\nHorizontal line: event summary window\n\nVCD files provide signal-level waveform evidence",{fill:C.white,line:C.line,size:18,color:C.ink});
 box(s,905,470,280,60,"This slide links campaign parameters to observed event timing before ML begins.",{size:17,bold:true,color:C.navy});
 notes(s,"Source: final_seed_1_vs_5_timing.png; report section 4.14. When asked for live evidence, open the associated VCD file in a waveform viewer. The displayed line is an event summary, not a substitute for a waveform.");
}

// 7 graph
{
 const s=addTitle("Graph-based safety analysis","Declared paths connect a fault source to detection, aggregation and a safe-state concept",7);
 await image(s,"bottom_up_safety_architecture.png",55,140,720,460,"Controlled bottom-up safety graph");
 box(s,820,150,340,330,"Graph semantics\n\nNodes: selected RTL targets plus conceptual safety functions\n\nEdges: declared detection, alert, exception, integrity and safe-state relations\n\nGraph features: in-degree, out-degree, safe-state distance, reachability and propagation hops",{fill:C.white,line:C.line,size:19,color:C.ink});
 box(s,820,520,340,55,"The graph is a transparent research mapping, not an extracted full-SoC netlist.",{size:17,bold:true,color:C.red});
 notes(s,"Source: bottom_up_safety_architecture.png; report chapter 5. State explicitly which attributes are declared annotations, because this supports credibility during questioning.");
}

// 8 propagation matrix
{
 const s=addTitle("Failure propagation evidence","Measured response rates and declared graph depth remain traceable as separate quantities",8);
 await image(s,"final_fault_response_matrix.png",45,138,865,500,"Fault response matrix and propagation depth");
 box(s,940,155,250,320,"Matrix interpretation\n\nHeatmap: high-impact, alert and reset rate derived from completed records\n\nBars: mean annotated propagation depth\n\nUse: compare fault families, then inspect raw JSON, VCD and graph path for a particular row",{fill:C.white,line:C.line,size:18,color:C.ink});
 notes(s,"Source: final_fault_response_matrix.png; report section 5.6. The heatmap contains campaign-derived values. The propagation bar is an annotation from the declared graph. This separation is vital to the evidence argument.");
}

// 9 data and label construction
{
 const s=addTitle("Data engineering and label policy","Raw records become a consistent cross-design dataset only after validation and annotation",9);
 const a=box(s,70,210,190,95,"Raw JSON\nrun settings + observations",{fill:C.white,line:C.line,size:20,bold:true,color:C.navy,align:"center"});
 const b=box(s,330,210,190,95,"Validation\ncompleted runs only",{fill:C.white,line:C.line,size:20,bold:true,color:C.navy,align:"center"});
 const c=box(s,590,210,190,95,"Processed CSV\n216 measured rows",{fill:C.white,line:C.line,size:20,bold:true,color:C.navy,align:"center"});
 const d=box(s,850,210,190,95,"Annotation\ngraph path + hops",{fill:C.white,line:C.line,size:20,bold:true,color:C.navy,align:"center"});
 connector(s,a,b);connector(s,b,c);connector(s,c,d);
 bullets(s,["Measured: alert_seen, reset_seen, event cycles and harness coverage.","Derived: impact class, propagation path and priority components.","Provenance fields preserve design family, module, fault type and seed profile."],100,400,1010,135,21);
 box(s,110,560,980,50,"Impact class is a disclosed project rule for supervised learning. It is not an ASIL assignment or diagnostic coverage metric.",{size:18,bold:true,color:C.red,align:"center"});
 notes(s,"Sources: final report sections 4.10, 5.4, 6.1. Use this slide to answer how labels are acquired: simulator observations are recorded first, then a declared policy derives the impact class.");
}

// 10 ML model and validation
{
 const s=addTitle("Machine-learning protocol","Random Forest models are evaluated on modules excluded from their training folds",10);
 box(s,70,148,320,390,"Input features\n\nFault profile\ncycle, duration, magnitude, bit index\n\nRTL structure\nsource lines, decision counts, procedural constructs\n\nGraph context\ndegree, reachability, distance and hops",{fill:C.white,line:C.line,size:20,color:C.ink});
 const mdl=box(s,470,238,250,130,"Random Forest\nClassifier: fault impact\nRegressor: line coverage",{fill:"#E9F5F2",line:"#A6D6CB",size:22,bold:true,color:C.teal,align:"center"});
 const out=box(s,810,148,330,390,"Validation protocol\n\nLOMO: leave one complete module out\n\n6 folds × 36 held-out records\n\nOut-of-fold prediction supports triage ranking\n\nAvoids random row split leakage across the same target",{fill:C.white,line:C.line,size:20,color:C.ink});
 s.shapes.add({geometry:"rightArrow",position:{left:410,top:290,width:48,height:28},fill:C.blue,line:{style:"solid",fill:C.blue,width:1}});
 s.shapes.add({geometry:"rightArrow",position:{left:745,top:290,width:48,height:28},fill:C.blue,line:{style:"solid",fill:C.blue,width:1}});
 notes(s,"Source: final report chapter 6. Explain LOMO: each fold excludes all records from one module. This is stronger than random row splitting because source and harness traits of one target do not leak into both train and test data.");
}

// 11 model comparison
{
 const s=addTitle("Cross-module ML baseline comparison","Random Forest leads the tested classifier baselines in the current controlled corpus",11);
 await image(s,"final_lomo_model_comparison.png",55,140,690,430,"LOMO classification and coverage baseline comparison");
 const t=s.tables.add({rows:4,columns:3,left:790,top:175,width:365,height:195,values:[
  ["Model","Macro F1","Interpretation"],["Dummy most frequent","0.549","Class imbalance baseline"],["Logistic regression","0.548","Linear baseline"],["Random Forest","0.609","Best tested classifier"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<3;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:14,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:3,columnCount:3}).assign({textStyle:{typeface:font,fontSize:13,color:C.ink},margins:{left:7,right:7,top:5,bottom:5}});
 box(s,790,430,365,100,"Coverage regression\nRandom Forest mean LOMO MAE: 8.70 percentage points\nDummy mean MAE: 9.10 percentage points",{size:19,bold:true,color:C.navy});
 box(s,780,560,390,46,"Finding: measurable but modest improvement. Held-out module variation remains a key limitation.",{size:16,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final_lomo_model_comparison.png and final_lomo_model_comparison_summary.csv. Stress the comparison against baselines and the small corpus. Never describe 0.609 macro F1 as deployment-ready accuracy.");
}

// 12 OOF classification diagnostics
{
 const s=addTitle("Out-of-fold classification diagnostic","The confusion matrix makes both model behaviour and label imbalance visible",12);
 await image(s,"final_oof_confusion_matrix.png",85,142,650,480,"Out-of-fold impact class confusion matrix");
 box(s,790,165,360,250,"Evidence to discuss\n\nAll 216 predictions come from models that excluded the corresponding module during training.\n\nObserved labels: 190 high, 18 medium, 8 low.\n\nThe model identifies the dominant high class more often than rare classes.",{fill:C.white,line:C.line,size:20,color:C.ink});
 box(s,790,465,360,80,"Academic interpretation\nClass imbalance limits balanced generalisation. The next corpus must add benign and intermediate cases.",{size:18,bold:true,color:C.red});
 notes(s,"Source: final_oof_confusion_matrix.png. Ask the panel to read rows as observed labels and columns as held-out predictions. This slide demonstrates that limitations are measured and retained, not hidden.");
}

// 13 regression diagnostics
{
 const s=addTitle("Out-of-fold coverage regression diagnostic","The model estimates a controlled harness measurement, not full-design verification closure",13);
 await image(s,"final_oof_coverage_scatter.png",55,142,720,480,"Held-out coverage regression diagnostic");
 box(s,825,170,330,265,"How to read the plot\n\nDashed line: perfect agreement\n\nEach point: one held-out run\n\nColours: OpenTitan and Ibex design families\n\nOverall record-level OOF MAE: 8.70 percentage points",{fill:C.white,line:C.line,size:19,color:C.ink});
 box(s,825,490,330,64,"Use: exploratory triage signal. Do not use it as sign-off, diagnostic coverage or complete upstream RTL coverage.",{size:17,bold:true,color:C.red});
 notes(s,"Source: final_oof_coverage_scatter.png and final report section 6.10. The output predicts harness line coverage, which is an analysis descriptor; it does not replace verification closure.");
}

// 14 priority
{
 const s=addTitle("Evidence-based prioritisation","Graph, criticality, complexity and held-out ML risk combine into a disclosed review queue",14);
 await image(s,"ai_safety_analysis_priority_queue.png",55,140,630,460,"Safety analysis activity priority queue");
 await image(s,"prioritisation_evaluation.png",710,140,465,300,"Prioritisation evaluation plot");
 box(s,715,475,450,82,"K=50 result\nML-only: Precision@K 0.900, NDCG 0.913\nRandom: Precision@K 0.879, NDCG 0.877",{size:18,bold:true,color:C.navy,align:"center"});
 box(s,130,620,990,35,"The high random baseline follows from the 190/216 high-impact label balance. The combined score requires calibration, so the report keeps this finding visible.",{size:15,bold:true,color:C.red,align:"center"});
 notes(s,"Sources: ai_safety_analysis_priority_queue.png, prioritisation_evaluation.png, and report section 8.5. This is a queue for analysis order, not an automotive severity score or a safety approval decision.");
}

// 15 Safety mechanism candidates
{
 const s=addTitle("Safety-mechanism recommendation","A deterministic taxonomy maps ranked fault families to review candidates",15);
 const t=s.tables.add({rows:7,columns:3,left:70,top:145,width:890,height:410,values:[
  ["Candidate mechanism","Controlled context","Purpose of engineering review"],
  ["watchdog timeout monitor","Timing or request stall","Check missing or delayed progress detection"],
  ["memory integrity monitor","Data integrity or bus error","Check error indication visibility"],
  ["execution result monitor","ALU operand, operator or result","Check independent result detection"],
  ["control-state monitor","CSR, exception or interrupt","Check control-state and exception visibility"],
  ["alert integrity monitor","Alert pulse or escalation","Check alert delivery and acknowledgement"],
  ["safe-state reaction review","High-impact path","Check declared reaction path"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<3;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:15,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:6,columnCount:3}).assign({textStyle:{typeface:font,fontSize:14,color:C.ink},margins:{left:8,right:8,top:6,bottom:6}});
 box(s,1010,165,180,255,"Output evidence\n\n41 candidate records\n\n18 ranked target-fault groups\n\nEach record carries rank, fault type, priority score and candidate purpose",{fill:C.white,line:C.line,size:19,bold:true,color:C.navy,align:"center"});
 box(s,120,590,950,44,"Candidates initiate human review. They do not show that a safety mechanism has been implemented or certified.",{size:17,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final_candidate_safety_mechanism_recommendations.csv and report section 8.8. Explain that rule-based candidate selection is deterministic and versioned. An engineer must still assess diagnostic coverage, independence, timing and implementation feasibility.");
}

// 16 AI integration
{
 const s=addTitle("AI safety copilot and guardrails","The LLM explains permitted evidence packets and cannot change numerical results",16);
 const p=box(s,75,240,245,130,"Evidence packet\nrank, fault type, graph context, OOF risk, measured counts, allowed mechanisms",{fill:C.white,line:C.line,size:19,bold:true,color:C.navy,align:"center"});
 const llm=box(s,490,240,245,130,"Optional local LLM\nOllama llama3.2\nDrafts explanation and next verification action",{fill:"#F0ECFB",line:"#C8BDE8",size:19,bold:true,color:C.violet,align:"center"});
 const val=box(s,905,240,245,130,"Validation gate\nallowed taxonomy IDs\nhuman review required\nunchanged scope statement",{fill:"#E9F5F2",line:"#A6D6CB",size:19,bold:true,color:C.teal,align:"center"});
 connector(s,p,llm);connector(s,llm,val);
 bullets(s,["The LLM does not run Verilator, modify RTL, derive labels or calculate numerical metrics.","If output changes the scope or proposes an unsupported mechanism, the validator rejects it.","Human review remains mandatory for every candidate mechanism or verification action."],120,470,1020,120,20);
 notes(s,"Source: final report chapter 7. The AI layer remains downstream of evidence and has a narrow contract. It is a guarded communication aid, not an autonomous safety decision-maker.");
}

// 17 dashboard
{
 const s=addTitle("Integrated results dashboard","A single view links campaign completeness, ML results and review candidates",17);
 await image(s,"final_kpi_dashboard.png",45,135,855,500,"Final KPI dashboard");
 box(s,940,155,230,82,"Campaign\n216 records\n6 targets",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 box(s,940,275,230,82,"Validation\n6 LOMO folds\nOOF predictions",{fill:C.white,line:C.line,size:22,bold:true,color:C.teal,align:"center"});
 box(s,940,395,230,82,"Recommendation\n41 candidates\nHuman review",{fill:C.white,line:C.line,size:22,bold:true,color:C.violet,align:"center"});
 box(s,940,535,230,52,"Evidence location\nCSV, JSON, VCD, LCOV and result figures",{size:15,bold:true,color:C.muted,align:"center"});
 notes(s,"Source: final_kpi_dashboard.png. Use this as a navigation slide during questions: each panel traces to an output directory listed in the final report appendix.");
}

// 18 reproducibility
{
 const s=addTitle("Live execution and evidence inspection","A viva demonstration can follow one scenario from source file to candidate recommendation",18);
 box(s,70,145,520,425,"Core commands\n\nconda activate myproject_mtech\ncd /Users/sinchanac/Documents/myproject_mtech\n\npython rtl_cad/scripts/run_final_analytics.py\npython -m pytest -q\n\nopen rtl_cad/results/final/figures/final_kpi_dashboard.png\nopen rtl_cad/results/final/ml/final_oof_predictions.csv",{fill:"#F7FAFC",line:C.line,size:18,color:C.ink});
 box(s,660,150,450,100,"Evidence trace for one scenario\nCampaign row → raw JSON → VCD and LCOV → processed dataset row → OOF prediction → priority queue → candidate mechanisms",{size:21,bold:true,color:C.navy,align:"center"});
 bullets(s,["Open source RTL: selected OpenTitan and Ibex modules.","Simulation: Verilator controlled harnesses and coverage artefacts.","Analytics: Python, pandas, scikit-learn and matplotlib.","AI: optional Ollama provider with structured output validation."],680,300,410,220,18);
 box(s,630,570,510,46,"Automated test result: 27 passed. This validates pipeline checks, not hardware certification.",{size:17,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report Appendix A and project execution results. Use this slide if faculty asks for a live demo. Make clear exactly what pytest validates.");
}

// 19 conclusion
{
 const s=addTitle("Conclusions and final research position","A reproducible RTL safety-analysis prototype with transparent boundaries",19);
 box(s,80,150,330,300,"What the project demonstrates\n\nA traceable workflow across RTL, controlled simulation, data engineering, graph annotation, held-out ML, ranking and guarded AI explanation.",{fill:C.white,line:C.line,size:23,bold:true,color:C.navy});
 box(s,475,150,330,300,"What the results show\n\n216 measured records across six targets. Random Forest modestly improves tested classifier baselines. Evidence supports an ordered safety-analysis workflow.",{fill:C.white,line:C.line,size:23,bold:true,color:C.teal});
 box(s,870,150,330,300,"What remains for future work\n\nBalanced fault classes, independent RTL designs, calibrated ranking, graph neural networks, formal properties and human-in-the-loop evaluation.",{fill:C.white,line:C.line,size:23,bold:true,color:C.violet});
 box(s,105,540,1050,60,"Final claim: the work provides evidence-grounded decision support for RTL safety analysis. It does not claim ISO 26262 certification, production generalisation or implemented safety mechanisms.",{size:20,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report conclusion and limitations. Close by restating the central scientific contribution and the scope boundary.");
}

// 20 roadmap
{
 const s=addTitle("Presentation roadmap","The extended deck follows the same evidence order used by the implementation",20);
 const items=["Research problem and scope","RTL corpus and controlled campaign","CAD execution and generated artefacts","Graph-based safety and propagation","Machine learning and validation","Prioritisation, safety mechanisms and AI","Live execution, results and limitations"];
 items.forEach((v,i)=>{const x=85+(i%4)*285;const y=165+Math.floor(i/4)*175;box(s,x,y,235,95,`${i+1}. ${v}`,{fill:i<3?"#EAF2F8":i<5?"#E9F5F2":"#F0ECFB",line:C.line,size:18,bold:true,color:C.navy,align:"center"});});
 box(s,110,545,1020,52,"Narrative rule for the viva: show a measured artefact before showing any derived graph, ML output, ranking or AI explanation.",{size:20,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report structure. Use this agenda to signal that the presentation will distinguish observation from interpretation throughout.");
}

// 21 software
{
 const s=addTitle("Software and execution environment","The implementation uses an open-source, reproducible RTL analysis stack on macOS",21);
 const columns=[
  ["Development","macOS on Apple Silicon\nVS Code\nGit\nMiniconda environment"],
  ["RTL CAD execution","SystemVerilog RTL\nVerilator simulation\nverilator_coverage and LCOV\nVCD waveform output"],
  ["Data and ML","Python 3.12\npandas and NumPy\nscikit-learn Random Forest\nmatplotlib"],
  ["AI assistance","Ollama local provider\nllama3.2 optional model\nJSON evidence packet\nRule validation gate"]
 ];
 columns.forEach((v,i)=>box(s,55+i*300,175,265,280,`${v[0]}\n\n${v[1]}`,{fill:C.white,line:C.line,size:20,bold:false,color:C.ink,align:"center"}));
 box(s,145,540,990,48,"Open-source RTL plus open-source tools enable replayable research evidence without a commercial EDA dependency.",{size:19,bold:true,color:C.navy,align:"center"});
 notes(s,"Source: final report Appendix A and project environment. Do not claim Yosys or GTKWave results if the particular evidence was not produced by those tools; Verilator, coverage and VCD are the primary execution tools.");
}

// 22 source and provenance
{
 const s=addTitle("Open-source inputs and provenance","Selected OpenTitan and Ibex files are retained as upstream RTL provenance",22);
 box(s,70,160,440,235,"OpenTitan reference targets\n\naon_timer: timing and wakeup behaviour\nsram_ctrl: memory-control integrity context\nalert_handler: safety alert aggregation\n\nRepository role: security and control IP reference",{fill:C.white,line:C.line,size:21,color:C.ink});
 box(s,770,160,440,235,"Ibex reference targets\n\nibex_alu: result integrity context\nibex_load_store_unit: data access and bus error context\nibex_cs_registers: control-state and exception context\n\nRepository role: RISC-V core RTL reference",{fill:C.white,line:C.line,size:21,color:C.ink});
 s.shapes.add({geometry:"rightArrow",position:{left:550,top:250,width:160,height:55},fill:C.blue,line:{style:"solid",fill:C.blue,width:1}});
 box(s,170,490,940,72,"The study selects six modules. It does not execute, prove, or certify the complete OpenTitan or Ibex SoC.",{size:21,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report chapter 3. Make the provenance and selection boundary explicit: upstream source is reused as study material, while the project contributes controlled testbench interfaces and analysis scripts.");
}

// 23 execution command order
{
 const s=addTitle("Primary execution sequence","The project runs as small scripts with inspectable file interfaces",23);
 const t=s.tables.add({rows:7,columns:3,left:70,top:145,width:1110,height:405,values:[
  ["Execution stage","Primary command or script","Evidence produced"],
  ["Environment check","preflight.py","Tool and source availability"],
  ["Corpus and graph","prepare_final_corpus.py, build_final_safety_graph.py","Six-target manifest and graph features"],
  ["Campaign plan","build_final_campaign_plan.py","216 experiment definitions"],
  ["Simulation","run_verilator_campaign.py and Ibex runners","Raw JSON, VCD and coverage artefacts"],
  ["Analytics","ingest_final_measurements.py, run_final_analytics.py","Processed dataset, figures and summaries"],
  ["Validation","pytest -q","Pipeline integrity checks"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<3;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:16,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:6,columnCount:3}).assign({textStyle:{typeface:font,fontSize:15,color:C.ink},margins:{left:8,right:8,top:6,bottom:6}});
 box(s,145,595,990,40,"Key principle: each stage reads a declared input and writes an artefact that can be opened during the viva.",{size:18,bold:true,color:C.navy,align:"center"});
 notes(s,"Source: final report sections 4.1-4.11. This slide introduces the primary scripts requested by the examiner. Each following slide explains a group in more depth.");
}

// 24 main script categories
{
 const s=addTitle("Primary scripts and responsibilities","Scripts separate source preparation, simulation, analytics and decision support",24);
 const t=s.tables.add({rows:6,columns:3,left:70,top:140,width:1110,height:440,values:[
  ["Script group","Representative files","Purpose"],
  ["Source preparation","extract_rtl_features.py, extract_rtl_hierarchy.py","Create lexical and hierarchy descriptors from selected RTL"],
  ["Campaign control","build_final_campaign_plan.py","Assign target, fault group and deterministic seed profile"],
  ["Simulation runners","run_verilator_campaign.py, run_ibex_alu_campaign.py, run_ibex_lsu_campaign.py, run_ibex_csr_campaign.py","Compile controlled harnesses and persist per-run evidence"],
  ["Evidence analytics","ingest_final_measurements.py, annotate_propagation.py, run_final_analytics.py","Validate measured rows, add declared annotations and make graphs"],
  ["ML and decision support","evaluate_final_ml.py, prioritize_final_safety_analysis.py, recommend_safety_mechanisms.py, safety_copilot.py","Hold out modules, rank review work and draft guarded explanations"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<3;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:15,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:5,columnCount:3}).assign({textStyle:{typeface:font,fontSize:14,color:C.ink},margins:{left:8,right:8,top:6,bottom:6}});
 notes(s,"Source: final report Appendices C-H. A useful cross-question answer: scripts do not hide each other. The runner creates measurements; later scripts consume saved measurements.");
}

// 25 fault injection
{
 const s=addTitle("Fault injection at the controlled harness boundary","Testbenches perturb selected interfaces while keeping the upstream RTL source traceable",25);
 const a=box(s,70,220,220,105,"Selected RTL module\nExample: ibex_alu or sram_ctrl",{fill:C.white,line:C.line,size:21,bold:true,color:C.navy,align:"center"});
 const b=box(s,395,220,220,105,"SystemVerilog testbench\ncontrolled injector and monitors",{fill:C.white,line:C.line,size:21,bold:true,color:C.navy,align:"center"});
 const c=box(s,720,220,220,105,"Fault profile\ncycle, duration, magnitude, bit index",{fill:C.white,line:C.line,size:21,bold:true,color:C.navy,align:"center"});
 const d=box(s,1045,220,150,105,"Observed\nalert, reset, coverage",{fill:C.white,line:C.line,size:20,bold:true,color:C.navy,align:"center"});
 connector(s,a,b);connector(s,b,c);connector(s,c,d);
 bullets(s,["Each module has three controlled fault groups and twelve deterministic profiles per group.","The testbench records injection controls and observed response in JSON, then emits waveform and coverage artefacts.","The injected scenario is an experimental stimulus. It does not assert a silicon fault model or an upstream RTL defect."],110,430,1010,130,20);
 notes(s,"Source: final report sections 4.6-4.9 and Appendix I. Describe the controlled boundary honestly: the project injects testbench scenarios around selected RTL, not arbitrary physical fault models in a manufactured SoC.");
}

// 26 CAD artefacts
{
 const s=addTitle("CAD execution and generated artefacts","Verilator connects RTL simulation to machine-learning-ready records",26);
 const a=box(s,65,185,200,105,"SystemVerilog\nRTL + testbench",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 const b=box(s,330,185,200,105,"Verilator\ncompile and simulate",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 const c=box(s,595,185,200,105,"VCD waveform\nsignal timing",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 const d=box(s,860,185,200,105,"LCOV coverage\nexecuted source lines",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 const e=box(s,500,430,280,105,"JSON measurement\nsettings + observations",{fill:"#E9F5F2",line:"#A6D6CB",size:22,bold:true,color:C.teal,align:"center"});
 connector(s,a,b);connector(s,b,c);connector(s,c,d);s.shapes.connect(c,e,{kind:"elbow",fromSide:"bottom",toSide:"top",line:{style:"solid",fill:C.blue,width:2},head:{type:"triangle",width:"sm",length:"sm"}});s.shapes.connect(d,e,{kind:"elbow",fromSide:"bottom",toSide:"right",line:{style:"solid",fill:C.blue,width:2},head:{type:"triangle",width:"sm",length:"sm"}});
 box(s,150,600,990,38,"CAD role in this dissertation: produce observable, replayable RTL evidence. It does not establish synthesis PPA or production timing closure.",{size:18,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report sections 4.7-4.10. CAD stands for the simulation and coverage execution layer here; results do not claim synthesis area, timing or power characteristics.");
}

// 27 evidence interfaces
{
 const s=addTitle("Evidence files and traceability","Every result can be traced back through a saved file interface",27);
 const items=[["Campaign plan CSV","Target, fault family, deterministic seed"],["Raw measurement JSON","Injection settings, alert/reset, coverage and file locations"],["VCD waveform","Signal-level event transitions"],["LCOV file","Executed line coverage from the controlled run"],["Processed CSV","216 validated, ML-ready measurement records"],["ML and ranking CSV","OOF predictions, priority score and candidate mechanisms"]];
 items.forEach((v,i)=>{const x=85+(i%3)*380;const y=165+Math.floor(i/3)*200;box(s,x,y,330,120,`${v[0]}\n\n${v[1]}`,{fill:C.white,line:C.line,size:19,bold:i===4,color:i===4?C.teal:C.ink,align:"center"});});
 box(s,130,585,1010,50,"For a viva demonstration, open one experiment ID in every evidence layer to show traceability from planned stimulus to review candidate.",{size:19,bold:true,color:C.navy,align:"center"});
 notes(s,"Source: final report Appendix B. Suggested live demonstration sequence: campaign plan row, raw JSON, VCD or LCOV, processed dataset row, OOF prediction, priority queue and recommendation record.");
}

// 28 module-to-mechanism mapping
{
 const s=addTitle("RTL module roles and safety-mechanism candidates","The mechanism taxonomy maps controlled contexts to review actions",28);
 const t=s.tables.add({rows:7,columns:4,left:45,top:135,width:1190,height:445,values:[
  ["RTL target","Functional safety context","Controlled fault example","Candidate review mechanism"],
  ["aon_timer","Timing and progress","counter or threshold disruption","watchdog timeout monitor"],
  ["sram_ctrl","Memory integrity","data or integrity-bit disturbance","memory integrity monitor"],
  ["alert_handler","Alert aggregation","pulse, escalation or acknowledgement","alert integrity monitor"],
  ["ibex_alu","Execution integrity","operand, operator or result disturbance","execution result monitor"],
  ["ibex_load_store_unit","Access and bus integrity","request stall or bus-error masking","watchdog or memory integrity monitor"],
  ["ibex_cs_registers","Control-state integrity","CSR, exception or interrupt disturbance","control-state monitor"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<4;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:15,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:6,columnCount:4}).assign({textStyle:{typeface:font,fontSize:14,color:C.ink},margins:{left:7,right:7,top:5,bottom:5}});
 box(s,120,605,1040,35,"The mapping recommends an engineering review focus. It does not prove the candidate mechanism exists in the upstream RTL or meets an ISO 26262 diagnostic requirement.",{size:16,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report Table K.1 and final recommendation taxonomy. Explain the correlation: each module role and fault family selects a candidate review mechanism through deterministic rules.");
}

// 29 graph features
{
 const s=addTitle("Graph features that support analysis prioritisation","Topology adds propagation context to RTL complexity and simulation evidence",29);
 const nodes=["in-degree","out-degree","safe-state distance","reaches safe state","propagation hops"];
 nodes.forEach((n,i)=>box(s,80+i*225,175,185,75,n,{fill:i===2?"#E9F5F2":C.white,line:C.line,size:18,bold:true,color:i===2?C.teal:C.navy,align:"center"}));
 box(s,130,330,1000,94,"Example interpretation: an RTL source that reaches the declared safe-state endpoint through more annotated hops has a different review context from an alert-aggregation source already near the endpoint.",{size:23,color:C.ink,align:"center"});
 bullets(s,["Graph features are compact descriptors of a declared controlled architecture.","They complement source-level RTL features such as conditional logic and procedural blocks.","They contribute to the priority calculation but do not claim extracted netlist connectivity."],140,480,1000,120,20);
 notes(s,"Source: final report sections 5.2-5.3. Explain each graph attribute as an analytical descriptor, not a physical-time or extracted interconnect measurement.");
}

// 30 ML data path
{
 const s=addTitle("ML inputs, targets and outputs","The learning layer predicts two project-defined outcomes from structured evidence",30);
 const a=box(s,85,180,275,255,"Inputs\n\nFault-profile controls\nStatic RTL descriptors\nGraph descriptors\nCampaign context",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 const b=box(s,500,215,265,185,"Random Forest models\n\nClassifier: high, medium, low impact class\n\nRegressor: controlled line coverage",{fill:"#E9F5F2",line:"#A6D6CB",size:22,bold:true,color:C.teal,align:"center"});
 const c=box(s,905,180,275,255,"Outputs\n\nOut-of-fold class probability\nCoverage estimate\nEvidence contribution to review prioritisation",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy,align:"center"});
 s.shapes.add({geometry:"rightArrow",position:{left:390,top:285,width:75,height:35},fill:C.blue,line:{style:"solid",fill:C.blue,width:1}});s.shapes.add({geometry:"rightArrow",position:{left:795,top:285,width:75,height:35},fill:C.blue,line:{style:"solid",fill:C.blue,width:1}});
 box(s,145,545,990,45,"Random Forest is selected for an inspectable, non-linear tabular baseline. It is evaluated with LOMO rather than a random row split.",{size:18,bold:true,color:C.navy,align:"center"});
 notes(s,"Source: final report chapter 6. Clarify that model predictions are not direct safety decisions. The outputs enter an analysis-priority workflow and remain subject to evidence review.");
}

// 31 metrics
{
 const s=addTitle("Held-out results by module","Leave-one-module-out evaluation shows target-dependent transfer performance",31);
 const t=s.tables.add({rows:8,columns:4,left:145,top:145,width:950,height:370,values:[
  ["Held-out module","Records","Macro F1","Coverage MAE pp"],
  ["alert_handler","36","0.484","9.846"],["aon_timer","36","0.455","1.339"],["ibex_alu","36","0.719","12.794"],
  ["ibex_cs_registers","36","0.826","12.525"],["ibex_load_store_unit","36","0.719","14.132"],["sram_ctrl","36","0.455","1.574"],["Mean","216","0.609","8.702"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<4;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:16,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:7,columnCount:4}).assign({textStyle:{typeface:font,fontSize:16,color:C.ink},margins:{left:8,right:8,top:6,bottom:6}});
 box(s,165,575,910,45,"Interpretation: module transfer varies substantially. The study reports this variation as a limitation and motivation for a larger balanced corpus.",{size:19,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final_leave_one_module_out_metrics.csv and final report Table 8.1. Explain that each held-out module represents 36 completely unseen records. Values are not a claim of cross-industry generalisation.");
}

// 32 automated tests
{
 const s=addTitle("Automated tests and what they prove","Software tests protect the reproducibility of the analysis pipeline",32);
 const t=s.tables.add({rows:6,columns:3,left:100,top:150,width:1080,height:350,values:[
  ["Test category","What the test checks","What it does not prove"],
  ["File and metadata checks","Expected inputs, outputs, row counts and scope strings","Correctness of physical hardware"],
  ["Campaign evidence checks","Completed raw records and required fields","Absence of RTL bugs"],
  ["ML protocol checks","OOF and LOMO output presence and consistency","Production prediction performance"],
  ["Recommendation checks","Allowed taxonomy and scope validation","Mechanism implementation or certification"],
  ["Guardrail checks","Human-review flag and permitted mechanism IDs","Safety approval by the LLM"]
 ]});
 t.styleOptions={headerRow:true,bandedRows:true};t.borders.assign({style:"solid",fill:C.line,width:1});for(let i=0;i<3;i++){t.getCell(0,i).fill=C.navy;t.getCell(0,i).text.style={typeface:font,fontSize:16,bold:true,color:C.white};}t.cells.block({row:1,column:0,rowCount:5,columnCount:3}).assign({textStyle:{typeface:font,fontSize:15,color:C.ink},margins:{left:8,right:8,top:6,bottom:6}});
 box(s,220,570,840,48,"Execution evidence: 27 automated tests passed. This confirms programmed pipeline invariants only.",{size:20,bold:true,color:C.red,align:"center"});
 notes(s,"Source: project pytest result and final report section 4.11. This is a key viva question: explain exactly what a passing test suite verifies and what it cannot verify.");
}

// 33 viva demonstration
{
 const s=addTitle("Suggested live viva demonstration","Use one experiment ID to prove the complete evidence trail",33);
 const steps=["Open the campaign-plan row and identify target, fault type and seed profile","Open the raw JSON record and explain injection settings and observed signals","Open the VCD or coverage artefact to show simulation evidence","Open the processed dataset row and distinguish measured fields from annotations","Open the held-out prediction and priority queue entry","Open the candidate-mechanism record and explain required human review"];
 steps.forEach((v,i)=>{const x=95+(i%2)*565;const y=145+Math.floor(i/2)*145;box(s,x,y,500,95,`${i+1}. ${v}`,{fill:C.white,line:C.line,size:18,bold:true,color:C.ink,align:"center"});});
 box(s,155,610,970,36,"This sequence demonstrates execution first, analysis second, recommendation last.",{size:19,bold:true,color:C.navy,align:"center"});
 notes(s,"Source: final report section 9.4 and Appendix A/B. Use this slide as your rehearsal plan. Replace generic words with the chosen experiment ID during the viva.");
}

// 34 final defence
{
 const s=addTitle("Final defence summary","The dissertation contributes an auditable research workflow for RTL safety analysis",34);
 box(s,95,165,340,260,"Evidence contribution\n\nSix selected open-source RTL targets\n216 completed controlled campaign records\nRaw JSON, VCD, LCOV and processed data lineage",{fill:C.white,line:C.line,size:22,bold:true,color:C.navy});
 box(s,470,165,340,260,"ML contribution\n\nLOMO protocol across six module folds\nRandom Forest baseline comparison\nOOF predictions support transparent analysis triage",{fill:C.white,line:C.line,size:22,bold:true,color:C.teal});
 box(s,845,165,340,260,"Safety and AI contribution\n\nDeclared propagation graph\n41 rule-based review candidates\nGuarded AI explanation with human review",{fill:C.white,line:C.line,size:22,bold:true,color:C.violet});
 box(s,135,535,1010,58,"Defensible conclusion: the implementation supports evidence-grounded analysis prioritisation for research. It does not claim ISO 26262 certification, production deployment or completed safety-mechanism implementation.",{size:20,bold:true,color:C.red,align:"center"});
 notes(s,"Source: final report conclusions. Thank the panel, then invite questions. Keep the scope boundary intact in the final answer.");
}

await fs.mkdir(BUILD,{recursive:true}); await fs.mkdir(FINALIZER,{recursive:true}); await fs.mkdir(path.dirname(FINAL),{recursive:true});
const candidate=path.join(FINALIZER,"final_viva_candidate.pptx");
await (await PresentationFile.exportPptx(pres)).save(candidate);
const requirements={explicitTotalSlideCount:34,requiredNativeTableOwnerSlides:[4,11,15,23,24,28,31,32],requiredNativeChartOwnerSlides:[],materializeLiteralChartWorkbooks:false};
await finalizePresentation({ ...requirements,workspaceDir:PROJECT,candidatePath:candidate,finalPath:FINAL,pythonExecutable:RUNTIME_PYTHON,integrityValidatorPath:path.join(SKILL_DIR,"container_tools/inspect_presentation_package_integrity.py"),layoutValidatorPath:path.join(SKILL_DIR,"container_tools/inspect_presentation_layout_geometry.py"),layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry","--validate-heading-fit","--require-native-table-slide","4","--require-native-table-slide","11","--require-native-table-slide","15","--require-native-table-slide","23","--require-native-table-slide","24","--require-native-table-slide","28","--require-native-table-slide","31","--require-native-table-slide","32"],fontPolicy:{basis:"design",families:[font]},verifyArtifactToolImport:true,receiptPath:path.join(FINALIZER,"final_viva_34_validation.json")});
console.log(FINAL);
