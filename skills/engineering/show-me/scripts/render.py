#!/usr/bin/env python3
"""Render a Show Me DSL JSON document as a self-contained HTML artifact."""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import html
import json
import re
from pathlib import Path
from typing import Any


COLORS = {
    "entry": ("#ede9fe", "#7c3aed"),
    "logic": ("#dbeafe", "#2563eb"),
    "data": ("#e0f2fe", "#0284c7"),
    "persistence": ("#dcfce7", "#16a34a"),
    "external": ("#ffedd5", "#ea580c"),
    "test": ("#f3e8ff", "#9333ea"),
    "unknown": ("#fee2e2", "#dc2626"),
}
STATUS_COLORS = {
    "changed": ("#fae8ff", "#a21caf"),
    "primary": ("#eff6ff", "#2563eb"),
    "supporting": ("#f8fafc", "#64748b"),
    "external": ("#fff7ed", "#ea580c"),
    "unknown": ("#fef2f2", "#dc2626"),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="Show Me DSL JSON file")
    parser.add_argument("--output", type=Path, help="HTML output path")
    parser.add_argument(
        "--archive-dir",
        type=Path,
        help="Write a timestamped HTML and DSL pair, then update manifest.json",
    )
    return parser.parse_args()


def load_document(path: Path) -> dict[str, Any]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"Invalid Show Me JSON at {path}:{error.lineno}: {error.msg}") from error
    if not isinstance(document, dict):
        raise SystemExit("The Show Me document must be a JSON object.")
    if not document.get("title"):
        raise SystemExit("The Show Me document needs a non-empty title.")
    if not isinstance(document.get("nodes", []), list):
        raise SystemExit("The Show Me document field 'nodes' must be an array.")
    if not isinstance(document.get("edges", []), list):
        raise SystemExit("The Show Me document field 'edges' must be an array.")
    return document


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or "show-me"


def calculate_positions(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> dict[str, tuple[float, float]]:
    if not nodes:
        return {}

    node_ids = [str(node.get("id", f"node-{index}")) for index, node in enumerate(nodes)]
    known_ids = set(node_ids)
    incoming = {node_id: 0 for node_id in node_ids}
    outgoing: dict[str, list[str]] = {node_id: [] for node_id in node_ids}

    for edge in edges:
        source = str(edge.get("from", ""))
        target = str(edge.get("to", ""))
        if source in known_ids and target in known_ids and source != target:
            outgoing[source].append(target)
            incoming[target] += 1

    ranks: dict[str, int] = {}
    queue = [node_id for node_id in node_ids if incoming[node_id] == 0]
    if not queue:
        queue = [node_ids[0]]

    while queue:
        current = queue.pop(0)
        current_rank = ranks.get(current, 0)
        for target in outgoing[current]:
            ranks[target] = max(ranks.get(target, 0), current_rank + 1)
            incoming[target] -= 1
            if incoming[target] == 0:
                queue.append(target)

    for node_id in node_ids:
        ranks.setdefault(node_id, 0)

    grouped: dict[int, list[str]] = {}
    for node_id, rank in ranks.items():
        grouped.setdefault(rank, []).append(node_id)

    positions: dict[str, tuple[float, float]] = {}
    for rank, group in grouped.items():
        for index, node_id in enumerate(group):
            positions[node_id] = (180 + rank * 260, 120 + index * 150)
    return positions


def graph_svg(document: dict[str, Any]) -> str:
    nodes = document.get("nodes", [])
    edges = document.get("edges", [])
    positions = calculate_positions(nodes, edges)
    width = max((x for x, _ in positions.values()), default=500) + 260
    height = max((y for _, y in positions.values()), default=130) + 130
    node_width = 210
    node_height = 92

    lines: list[str] = [
        f'<svg class="graph" style="width:{width}px; min-width:{width}px; max-width:none" viewBox="0 0 {width} {height}" role="img" aria-label="Code flow graph">',
        '<defs><marker id="arrow" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#94a3b8"/></marker></defs>',
    ]

    for edge in edges:
        source = str(edge.get("from", ""))
        target = str(edge.get("to", ""))
        if source not in positions or target not in positions:
            continue
        x1, y1 = positions[source]
        x2, y2 = positions[target]
        start_x = x1 + node_width
        end_x = x2
        curve = max(40, abs(end_x - start_x) * 0.35)
        path = f"M {start_x} {y1 + node_height / 2} C {start_x + curve} {y1 + node_height / 2}, {end_x - curve} {y2 + node_height / 2}, {end_x} {y2 + node_height / 2}"
        edge_class = "edge unknown" if edge.get("status") == "unknown" else "edge"
        label = html.escape(str(edge.get("label", "relates to")))
        label_x = (start_x + end_x) / 2
        label_y = (y1 + y2 + node_height) / 2 - 8
        lines.append(f'<path class="{edge_class}" d="{path}" marker-end="url(#arrow)"/>')
        lines.append(f'<text class="edge-label" x="{label_x}" y="{label_y}">{label}</text>')

    for index, node in enumerate(nodes):
        node_id = str(node.get("id", f"node-{index}"))
        x, y = positions[node_id]
        kind = str(node.get("kind", "logic"))
        status = str(node.get("status", "supporting"))
        fill, stroke = STATUS_COLORS.get(status, COLORS.get(kind, COLORS["logic"]))
        label = html.escape(str(node.get("label", node_id)))
        detail = html.escape(str(node.get("detail", "")))
        lines.append(
            f'<g class="node" data-node-id="{html.escape(node_id)}" tabindex="0" role="button" '
            f'aria-label="{label}"><rect x="{x}" y="{y}" width="{node_width}" height="{node_height}" '
            f'rx="18" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
        )
        lines.append(f'<text class="node-label" x="{x + 18}" y="{y + 30}">{label}</text>')
        if detail:
            short_detail = detail if len(detail) <= 55 else detail[:52] + "…"
            lines.append(f'<text class="node-detail" x="{x + 18}" y="{y + 55}">{short_detail}</text>')
        lines.append(f'<text class="node-kind" x="{x + 18}" y="{y + 77}">{html.escape(kind)} · {html.escape(status)}</text></g>')

    lines.append("</svg>")
    return "".join(lines)


def details_json(document: dict[str, Any]) -> str:
    return json.dumps(document, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render_html(document: dict[str, Any], source_name: str) -> str:
    nodes = document.get("nodes", [])
    sections = document.get("sections", [])
    scope = document.get("scope", {})
    scope_items = [
        ("view", document.get("view", "overview")),
        ("path", scope.get("path")),
        ("commit", scope.get("commit")),
        ("generated", scope.get("generated_at")),
    ]
    chips = "".join(
        f'<span class="chip"><b>{html.escape(key)}</b>{html.escape(str(value))}</span>'
        for key, value in scope_items
        if value
    )
    section_markup = "".join(
        f'<section><h3>{html.escape(str(section.get("title", "Notes")))}</h3>'
        f'<ul>{"".join(f"<li>{html.escape(str(item))}</li>" for item in section.get("items", []))}</ul></section>'
        for section in sections
    )
    open_questions = document.get("open_questions", [])
    next_steps = document.get("next_steps", [])
    question_markup = "".join(f"<li>{html.escape(str(item))}</li>" for item in open_questions)
    next_markup = "".join(f"<li>{html.escape(str(item))}</li>" for item in next_steps)
    graph_note = "scroll to explore · " if len(nodes) > 8 else ""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(str(document["title"]))} · Show Me</title>
<style>
:root {{
  color-scheme: light;
  --ink: #172033;
  --muted: #64748b;
  --line: #e2e8f0;
  --panel: #ffffff;
  --canvas: #f8fafc;
  --accent: #7c3aed;
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; color: var(--ink); background: linear-gradient(135deg, #f8fafc 0%, #f5f3ff 100%); }}
main {{ max-width: 1440px; margin: 0 auto; padding: 36px 32px 64px; }}
header {{ display: flex; justify-content: space-between; gap: 24px; align-items: flex-start; margin-bottom: 22px; }}
.eyebrow {{ color: var(--accent); font-size: 12px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; }}
h1 {{ margin: 7px 0 10px; font-size: clamp(28px, 4vw, 48px); letter-spacing: -.04em; }}
.summary {{ max-width: 760px; margin: 0; color: #475569; font-size: 17px; line-height: 1.6; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 7px; justify-content: flex-end; max-width: 460px; }}
.chip {{ border: 1px solid #ddd6fe; border-radius: 999px; padding: 7px 11px; color: #5b21b6; background: rgba(255,255,255,.72); font: 12px ui-monospace, SFMono-Regular, Menlo, monospace; }}
.chip b {{ margin-right: 6px; color: #94a3b8; font-weight: 500; }}
.layout {{ display: grid; grid-template-columns: minmax(0, 1fr) 330px; gap: 18px; align-items: start; }}
.panel {{ background: rgba(255,255,255,.88); border: 1px solid rgba(226,232,240,.9); border-radius: 24px; box-shadow: 0 20px 55px rgba(51, 65, 85, .08); overflow: hidden; }}
.panel-head {{ display: flex; justify-content: space-between; align-items: center; padding: 17px 20px; border-bottom: 1px solid var(--line); }}
.panel-head h2 {{ margin: 0; font-size: 14px; letter-spacing: .03em; }}
.panel-head span {{ color: var(--muted); font-size: 12px; }}
.graph-wrap {{ min-height: 540px; overflow: auto; padding: 14px; background: radial-gradient(circle at 18% 12%, #fff, var(--canvas) 65%); }}
.graph {{ min-width: 740px; width: 100%; height: auto; }}
.edge {{ fill: none; stroke: #94a3b8; stroke-width: 2; }}
.edge.unknown {{ stroke: #dc2626; stroke-dasharray: 7 7; }}
.edge-label {{ fill: #64748b; font-size: 12px; font-weight: 650; text-anchor: middle; }}
.node {{ cursor: pointer; outline: none; transition: opacity .16s; }}
.node:hover rect, .node:focus rect, .node.selected rect {{ filter: drop-shadow(0 8px 10px rgba(51,65,85,.16)); stroke-width: 3; }}
.node-label {{ fill: var(--ink); font-size: 15px; font-weight: 800; }}
.node-detail {{ fill: #475569; font-size: 11px; }}
.node-kind {{ fill: #64748b; font-size: 10px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }}
.side {{ display: grid; gap: 18px; }}
.side section {{ padding: 20px; }}
.side h2, .side h3 {{ margin: 0 0 10px; font-size: 14px; }}
.side p, .side li {{ color: #475569; font-size: 13px; line-height: 1.55; }}
.side ul {{ margin: 0; padding-left: 18px; }}
.details {{ min-height: 190px; }}
.details h3 {{ color: var(--accent); }}
.muted {{ color: var(--muted) !important; }}
code {{ color: #4c1d95; font-size: 11px; word-break: break-word; }}
.evidence {{ padding-left: 16px; }}
.evidence li {{ margin: 7px 0; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 8px 14px; padding: 13px 20px 17px; border-top: 1px solid var(--line); }}
.legend span {{ display: inline-flex; gap: 6px; align-items: center; color: var(--muted); font-size: 11px; }}
.dot {{ width: 9px; height: 9px; border-radius: 50%; background: var(--dot); }}
@media (max-width: 980px) {{
  header {{ display: block; }}
  .chips {{ justify-content: flex-start; margin-top: 17px; }}
  .layout {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<main>
  <header>
    <div>
      <div class="eyebrow">Show Me · {html.escape(source_name)}</div>
      <h1>{html.escape(str(document["title"]))}</h1>
      <p class="summary">{html.escape(str(document.get("summary", "No summary recorded.")))}</p>
    </div>
    <div class="chips">{chips}</div>
  </header>
  <div class="layout">
    <section class="panel">
      <div class="panel-head"><h2>Main path</h2><span>{len(nodes)} nodes · {graph_note}click a node for evidence</span></div>
      <div class="graph-wrap">{graph_svg(document)}</div>
      <div class="legend">
        <span><i class="dot" style="--dot:#7c3aed"></i>entry</span>
        <span><i class="dot" style="--dot:#2563eb"></i>primary</span>
        <span><i class="dot" style="--dot:#16a34a"></i>persistence</span>
        <span><i class="dot" style="--dot:#ea580c"></i>external</span>
        <span><i class="dot" style="--dot:#a21caf"></i>changed</span>
      </div>
    </section>
    <aside class="side">
      <section class="panel details" id="details">
        <h2>Selected node</h2>
        <p class="muted">Select a node to inspect its responsibility and code evidence.</p>
      </section>
      <section class="panel">
        {section_markup}
        {f"<h3>Open questions</h3><ul>{question_markup}</ul>" if question_markup else ""}
        {f"<h3>Next inspection points</h3><ul>{next_markup}</ul>" if next_markup else ""}
      </section>
    </aside>
  </div>
</main>
<script>
const showMeDocument = {details_json(document)};
const nodes = new Map(showMeDocument.nodes.map(node => [String(node.id), node]));
const details = document.querySelector("#details");
function renderDetails(node) {{
  const evidence = (node.evidence || []).map(item => {{
    const location = item.line ? `${{item.path}}:${{item.line}}` : item.path;
    const symbol = item.symbol ? ` · ${{item.symbol}}` : "";
    const note = item.note ? ` — ${{item.note}}` : "";
    return `<li><code>${{location}}${{symbol}}</code>${{note}}</li>`;
  }}).join("");
  details.innerHTML = `<h2>Selected node</h2><h3>${{node.label || node.id}}</h3>
    <p>${{node.detail || "No responsibility recorded."}}</p>
    <p><span class="chip">${{node.kind || "logic"}} · ${{node.status || "supporting"}}</span></p>
    ${{evidence ? `<ul class="evidence">${{evidence}}</ul>` : '<p class="muted">No code location recorded.</p>'}}`;
}}
document.querySelectorAll(".node").forEach(element => {{
  const select = () => {{
    document.querySelectorAll(".node").forEach(item => item.classList.remove("selected"));
    element.classList.add("selected");
    renderDetails(nodes.get(element.dataset.nodeId) || {{}});
  }};
  element.addEventListener("click", select);
  element.addEventListener("keydown", event => {{
    if (event.key === "Enter" || event.key === " ") {{ event.preventDefault(); select(); }}
  }});
}});
</script>
</body>
</html>
"""


def write_archive(document: dict[str, Any], archive_dir: Path) -> Path:
    archive_dir.mkdir(parents=True, exist_ok=True)
    generated = dt.datetime.now(dt.timezone.utc).astimezone().replace(microsecond=0)
    stamp = generated.strftime("%Y%m%d-%H%M%S")
    stem = f"{stamp}-{slugify(str(document['title']))}"
    html_path = archive_dir / f"{stem}.html"
    dsl_path = archive_dir / f"{stem}.json"
    archived_document = copy.deepcopy(document)
    archived_document.setdefault("scope", {})
    archived_document["scope"]["generated_at"] = generated.isoformat()
    dsl_path.write_text(json.dumps(archived_document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    html_path.write_text(render_html(archived_document, dsl_path.name), encoding="utf-8")

    manifest_path = archive_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"sessions": []}
    manifest.setdefault("sessions", [])
    manifest["sessions"].append(
        {
            "title": archived_document["title"],
            "view": archived_document.get("view", "overview"),
            "generated_at": archived_document["scope"].get("generated_at"),
            "html": html_path.name,
            "dsl": dsl_path.name,
        }
    )
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return html_path


def main() -> None:
    args = parse_args()
    document = load_document(args.input)
    if args.archive_dir:
        output = write_archive(document, args.archive_dir)
    else:
        output = args.output or args.input.with_suffix(".html")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render_html(document, args.input.name), encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
