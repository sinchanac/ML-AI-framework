"""Generate a simple reviewable HTML traceability report."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Template


TEMPLATE = """<!doctype html><html><head><meta charset='utf-8'><title>SoC Safety Prototype Report</title>
<style>body{font-family:-apple-system,BlinkMacSystemFont,sans-serif;margin:40px;color:#202124}table{border-collapse:collapse;width:100%;margin:16px 0}th,td{border:1px solid #ddd;padding:8px;text-align:left}th{background:#f1f3f4}code{background:#f6f8fa;padding:2px 4px}</style></head>
<body><h1>Graph Based SoC Safety Prototype Report</h1>
<p><strong>Scope:</strong> Synthetic research data only. Outputs require expert review and are not ISO 26262 certification evidence.</p>
<h2>Failure propagation</h2><p>Root: <code>{{ propagation.root }}</code></p><p>Affected nodes: {{ propagation.affected_nodes|join(', ') }}</p>
<h2>Risk ranked nodes</h2><table><tr><th>Node</th><th>Type</th><th>ASIL</th><th>Risk score</th><th>Diagnostic coverage</th></tr>
{% for row in risks %}<tr><td>{{row.node}}</td><td>{{row.type}}</td><td>{{row.asil}}</td><td>{{'%.3f'|format(row.risk_score)}}</td><td>{{'%.3f'|format(row.diagnostic_coverage)}}</td></tr>{% endfor %}</table>
<h2>ML baseline</h2><p>Accuracy: {{ metrics.accuracy }} | Macro F1: {{ metrics.macro_f1 }} | Top-3 accuracy: {{ metrics.top_3_accuracy }}</p>
<p>Interactive graph: <a href='soc_graph.html'>soc_graph.html</a></p></body></html>"""


def write_report(propagation: dict, risk_table, metrics: dict, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    html = Template(TEMPLATE).render(propagation=propagation, risks=risk_table.head(15).to_dict("records"), metrics=metrics)
    output.write_text(html, encoding="utf-8")
    return output
