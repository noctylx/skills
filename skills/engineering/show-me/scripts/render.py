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
    "entry": ("#eef2ff", "#4f46e5"),
    "logic": ("#eff6ff", "#2563eb"),
    "data": ("#ecfeff", "#0891b2"),
    "persistence": ("#f0fdf4", "#16a34a"),
    "external": ("#fff7ed", "#c2410c"),
    "test": ("#faf5ff", "#7e22ce"),
    "unknown": ("#fffbeb", "#b45309"),
}
STATUS_COLORS = {
    "changed": ("#f5f3ff", "#7c3aed"),
    "primary": ("#eff6ff", "#2563eb"),
    "supporting": ("#f8fafc", "#64748b"),
    "external": ("#fff7ed", "#ea580c"),
    "unknown": ("#fffbeb", "#b45309"),
}
NODE_WIDTH = 236
NODE_HEIGHT = 118
TRANSLATIONS = {
    "en": {
        "show_me": "Show Me",
        "language": "Language",
        "primary_path": "Primary path",
        "main_path": "Main path",
        "nodes": "{count} nodes",
        "navigation_hint": "drag to pan, wheel to zoom",
        "scroll_hint": "scroll to explore",
        "focus_path": "Focus path",
        "fit_all": "Fit all",
        "zoom_out": "Zoom out",
        "zoom_in": "Zoom in",
        "selected_node": "Selected node",
        "select_node": "Select a node to inspect its responsibility and code evidence.",
        "no_responsibility": "No responsibility recorded.",
        "no_code_location": "No code location recorded.",
        "open_questions": "Open questions",
        "next_steps": "Next inspection points",
        "view": "view",
        "path": "path",
        "commit": "commit",
        "generated": "generated",
        "view_flow": "flow",
        "view_module": "module",
        "view_change": "change",
        "view_impact": "impact",
        "entry": "entry",
        "logic": "logic",
        "data": "data",
        "persistence": "persistence",
        "external": "external",
        "test": "test",
        "unknown": "unknown",
        "primary": "primary path",
        "supporting": "supporting",
        "changed": "changed",
    },
    "zh-CN": {
        "show_me": "Show Me",
        "language": "语言",
        "primary_path": "主路径",
        "main_path": "主流程",
        "nodes": "{count} 个节点",
        "navigation_hint": "拖拽平移，滚轮缩放",
        "scroll_hint": "滚动查看",
        "focus_path": "聚焦主路径",
        "fit_all": "查看全图",
        "zoom_out": "缩小",
        "zoom_in": "放大",
        "selected_node": "选中的节点",
        "select_node": "选择节点后查看职责和代码证据。",
        "no_responsibility": "暂无职责说明。",
        "no_code_location": "暂无代码位置。",
        "open_questions": "待确认问题",
        "next_steps": "下一步检查",
        "view": "视图",
        "path": "范围",
        "commit": "提交",
        "generated": "生成时间",
        "view_flow": "流程",
        "view_module": "模块",
        "view_change": "改动",
        "view_impact": "影响",
        "entry": "入口",
        "logic": "逻辑",
        "data": "数据",
        "persistence": "持久化",
        "external": "外部系统",
        "test": "测试",
        "unknown": "未确认",
        "primary": "主路径",
        "supporting": "辅助关系",
        "changed": "已改动",
    },
    "ja": {
        "show_me": "Show Me",
        "language": "言語",
        "primary_path": "主要経路",
        "main_path": "メインフロー",
        "nodes": "{count} ノード",
        "navigation_hint": "ドラッグで移動、ホイールでズーム",
        "scroll_hint": "スクロールして表示",
        "focus_path": "主経路にフォーカス",
        "fit_all": "全体表示",
        "zoom_out": "縮小",
        "zoom_in": "拡大",
        "selected_node": "選択中のノード",
        "select_node": "ノードを選択すると責務とコード証拠を確認できます。",
        "no_responsibility": "責務の説明はありません。",
        "no_code_location": "コード位置はありません。",
        "open_questions": "未確認の質問",
        "next_steps": "次の確認ポイント",
        "view": "表示",
        "path": "範囲",
        "commit": "コミット",
        "generated": "生成日時",
        "view_flow": "フロー",
        "view_module": "モジュール",
        "view_change": "変更",
        "view_impact": "影響",
        "entry": "入口",
        "logic": "ロジック",
        "data": "データ",
        "persistence": "永続化",
        "external": "外部システム",
        "test": "テスト",
        "unknown": "未確認",
        "primary": "主要経路",
        "supporting": "補助関係",
        "changed": "変更済み",
    },
    "ko": {
        "show_me": "Show Me",
        "language": "언어",
        "primary_path": "주요 경로",
        "main_path": "메인 흐름",
        "nodes": "{count}개 노드",
        "navigation_hint": "드래그하여 이동하고 휠로 확대/축소",
        "scroll_hint": "스크롤하여 탐색",
        "focus_path": "주요 경로에 집중",
        "fit_all": "전체 보기",
        "zoom_out": "축소",
        "zoom_in": "확대",
        "selected_node": "선택한 노드",
        "select_node": "노드를 선택하면 역할과 코드 근거를 확인할 수 있습니다.",
        "no_responsibility": "역할 설명이 없습니다.",
        "no_code_location": "코드 위치가 없습니다.",
        "open_questions": "확인할 질문",
        "next_steps": "다음 확인 지점",
        "view": "보기",
        "path": "범위",
        "commit": "커밋",
        "generated": "생성 시간",
        "view_flow": "흐름",
        "view_module": "모듈",
        "view_change": "변경",
        "view_impact": "영향",
        "entry": "진입점",
        "logic": "로직",
        "data": "데이터",
        "persistence": "영속성",
        "external": "외부 시스템",
        "test": "테스트",
        "unknown": "미확인",
        "primary": "주요 경로",
        "supporting": "보조 관계",
        "changed": "변경됨",
    },
    "es": {
        "show_me": "Show Me",
        "language": "Idioma",
        "primary_path": "Ruta principal",
        "main_path": "Flujo principal",
        "nodes": "{count} nodos",
        "navigation_hint": "arrastra para mover y usa la rueda para ampliar",
        "scroll_hint": "desplázate para explorar",
        "focus_path": "Enfocar ruta",
        "fit_all": "Ver todo",
        "zoom_out": "Alejar",
        "zoom_in": "Acercar",
        "selected_node": "Nodo seleccionado",
        "select_node": "Selecciona un nodo para ver su responsabilidad y la evidencia de código.",
        "no_responsibility": "No hay una responsabilidad registrada.",
        "no_code_location": "No hay una ubicación de código registrada.",
        "open_questions": "Preguntas abiertas",
        "next_steps": "Siguientes puntos de revisión",
        "view": "vista",
        "path": "ruta",
        "commit": "commit",
        "generated": "generado",
        "view_flow": "flujo",
        "view_module": "módulo",
        "view_change": "cambio",
        "view_impact": "impacto",
        "entry": "entrada",
        "logic": "lógica",
        "data": "datos",
        "persistence": "persistencia",
        "external": "sistema externo",
        "test": "prueba",
        "unknown": "sin confirmar",
        "primary": "ruta principal",
        "supporting": "relación de apoyo",
        "changed": "modificado",
    },
    "fr": {
        "show_me": "Show Me",
        "language": "Langue",
        "primary_path": "Chemin principal",
        "main_path": "Flux principal",
        "nodes": "{count} nœuds",
        "navigation_hint": "faites glisser pour déplacer, molette pour zoomer",
        "scroll_hint": "faites défiler pour explorer",
        "focus_path": "Cibler le chemin",
        "fit_all": "Tout afficher",
        "zoom_out": "Réduire",
        "zoom_in": "Agrandir",
        "selected_node": "Nœud sélectionné",
        "select_node": "Sélectionnez un nœud pour voir son rôle et les preuves dans le code.",
        "no_responsibility": "Aucun rôle renseigné.",
        "no_code_location": "Aucun emplacement de code renseigné.",
        "open_questions": "Questions ouvertes",
        "next_steps": "Prochains points à vérifier",
        "view": "vue",
        "path": "chemin",
        "commit": "commit",
        "generated": "généré",
        "view_flow": "flux",
        "view_module": "module",
        "view_change": "modification",
        "view_impact": "impact",
        "entry": "entrée",
        "logic": "logique",
        "data": "données",
        "persistence": "persistance",
        "external": "système externe",
        "test": "test",
        "unknown": "à confirmer",
        "primary": "chemin principal",
        "supporting": "relation secondaire",
        "changed": "modifié",
    },
}
LANGUAGE_NAMES = {
    "en": "English",
    "zh-CN": "简体中文",
    "ja": "日本語",
    "ko": "한국어",
    "es": "Español",
    "fr": "Français",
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


def normalize_locale(value: Any) -> str:
    locale = str(value or "en").replace("_", "-")
    lower_locale = locale.lower()
    if lower_locale.startswith("zh"):
        return "zh-CN"
    for supported_locale in ("ja", "ko", "es", "fr"):
        if lower_locale.startswith(supported_locale):
            return supported_locale
    return "en"


def localized_labels(document: dict[str, Any]) -> tuple[str, dict[str, str]]:
    locale = normalize_locale(document.get("locale") or document.get("language"))
    return locale, TRANSLATIONS[locale]


def localized_value(labels: dict[str, str], value: str) -> str:
    return labels.get(value, value)


def calculate_positions(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    orientation: str = "horizontal",
) -> dict[str, tuple[float, float]]:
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
            if orientation == "vertical":
                positions[node_id] = (130 + index * (NODE_WIDTH + 45), 100 + rank * 190)
            else:
                positions[node_id] = (180 + rank * 260, 120 + index * 150)
    return positions


def graph_svg(document: dict[str, Any], orientation: str, labels: dict[str, str]) -> str:
    nodes = document.get("nodes", [])
    edges = document.get("edges", [])
    positions = calculate_positions(nodes, edges, orientation)
    node_width = NODE_WIDTH
    node_height = NODE_HEIGHT
    width = max((x for x, _ in positions.values()), default=500) + node_width + 180
    height = max((y for _, y in positions.values()), default=130) + node_height + 110
    focus_nodes = [
        node
        for index, node in enumerate(nodes)
        if (
            str(node.get("status", "")) in {"primary", "changed"}
            or str(node.get("kind", "")) == "entry"
        )
        and str(node.get("id", f"node-{index}")) in positions
    ]
    focus_positions = [
        positions[str(node.get("id", f"node-{index}"))]
        for index, node in enumerate(focus_nodes)
        if str(node.get("id", f"node-{index}")) in positions
    ]
    if focus_positions:
        focus_left = max(0, min(x for x, _ in focus_positions) - 36)
        focus_top = max(0, min(y for _, y in focus_positions) - 70)
        focus_right = min(width, max(x for x, _ in focus_positions) + node_width + 36)
        focus_bottom = min(height, max(y for _, y in focus_positions) + node_height + 70)
    else:
        focus_left, focus_top, focus_right, focus_bottom = 0, 0, width, height
    focus_width = max(1, focus_right - focus_left)
    focus_height = max(1, focus_bottom - focus_top)

    graph_class = "graph graph-vertical" if orientation == "vertical" else "graph graph-horizontal"
    graph_style = ' style="width:100%;height:auto;max-width:none"' if orientation == "vertical" else ""
    lines: list[str] = [
        f'<svg class="{graph_class}"{graph_style} viewBox="0 0 {width} {height}" data-graph-width="{width}" data-graph-height="{height}" data-focus-x="{focus_left}" data-focus-y="{focus_top}" data-focus-width="{focus_width}" data-focus-height="{focus_height}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Code flow graph">',
        '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L8,3 z"/></marker></defs>',
        '<g class="graph-content">',
    ]

    for edge in edges:
        source = str(edge.get("from", ""))
        target = str(edge.get("to", ""))
        if source not in positions or target not in positions:
            continue
        x1, y1 = positions[source]
        x2, y2 = positions[target]
        if orientation == "vertical":
            start_x = x1 + node_width / 2
            start_y = y1 + node_height
            end_x = x2 + node_width / 2
            end_y = y2
            curve = max(40, abs(end_y - start_y) * 0.35)
            path = f"M {start_x} {start_y} C {start_x} {start_y + curve}, {end_x} {end_y - curve}, {end_x} {end_y}"
            label_x = (start_x + end_x) / 2 + 12
            label_y = (start_y + end_y) / 2
        else:
            start_x = x1 + node_width
            start_y = y1 + node_height / 2
            end_x = x2
            end_y = y2 + node_height / 2
            curve = max(40, abs(end_x - start_x) * 0.35)
            path = f"M {start_x} {start_y} C {start_x + curve} {start_y}, {end_x - curve} {end_y}, {end_x} {end_y}"
            label_x = (start_x + end_x) / 2
            label_y = (start_y + end_y) / 2 - 8
        edge_class = "edge unknown" if edge.get("status") == "unknown" else "edge"
        label = html.escape(str(edge.get("label", "relates to")))
        lines.append(f'<path class="{edge_class}" d="{path}" marker-end="url(#arrow)"/>')
        lines.append(f'<text class="edge-label" x="{label_x}" y="{label_y}">{label}</text>')

    for index, node in enumerate(nodes):
        node_id = str(node.get("id", f"node-{index}"))
        x, y = positions[node_id]
        kind = str(node.get("kind", "logic"))
        status = str(node.get("status", "supporting"))
        fill, stroke = STATUS_COLORS.get(status, COLORS.get(kind, COLORS["logic"]))
        label = html.escape(str(node.get("label", node_id)))
        node_label = html.escape(str(node.get("label", node_id)))
        node_detail = html.escape(str(node.get("detail", "No responsibility recorded.")))
        node_kind = html.escape(localized_value(labels, kind))
        node_status = html.escape(localized_value(labels, status))
        lines.append(
            f'<g class="node" data-node-id="{html.escape(node_id)}">'
            f'<foreignObject x="{x}" y="{y}" width="{node_width}" height="{node_height}">'
            f'<button xmlns="http://www.w3.org/1999/xhtml" type="button" class="node-card" '
            f'data-node-id="{html.escape(node_id)}" aria-label="{label}" '
            f'style="--node-fill:{fill};--node-stroke:{stroke}">'
        )
        lines.append(
            f'<span class="node-label">{node_label}</span>'
            f'<span class="node-detail">{node_detail}</span>'
            f'<span class="node-kind" data-kind="{html.escape(kind)}" data-status="{html.escape(status)}">{node_kind} · {node_status}</span>'
            '</button></foreignObject></g>'
        )

    lines.append("</g></svg>")
    return "".join(lines)


def details_json(document: dict[str, Any]) -> str:
    return json.dumps(document, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def render_html(document: dict[str, Any], source_name: str) -> str:
    nodes = document.get("nodes", [])
    sections = document.get("sections", [])
    scope = document.get("scope", {})
    locale, labels = localized_labels(document)
    view = str(document.get("view", "overview"))
    scope_items = [
        ("view", labels["view"], localized_value(labels, f"view_{view}")),
        ("path", labels["path"], scope.get("path")),
        ("commit", labels["commit"], scope.get("commit")),
        ("generated", labels["generated"], scope.get("generated_at")),
    ]
    chips = "".join(
        f'<span class="chip"><b data-scope-label="{key}">{html.escape(label)}</b>'
        f'<span data-scope-value="{key}">{html.escape(str(value))}</span></span>'
        for key, label, value in scope_items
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
    questions_section = (
        f'<h3 data-i18n-key="open_questions">{html.escape(labels["open_questions"])}</h3>'
        f"<ul>{question_markup}</ul>"
        if question_markup
        else ""
    )
    next_steps_section = (
        f'<h3 data-i18n-key="next_steps">{html.escape(labels["next_steps"])}</h3>'
        f"<ul>{next_markup}</ul>"
        if next_markup
        else ""
    )
    graph_note = f"{labels['scroll_hint']} · " if len(nodes) > 8 else ""
    node_count = labels["nodes"].format(count=len(nodes))
    graph_hint = f"{node_count} · {graph_note}{labels['navigation_hint']}"
    labels_json = json.dumps(labels, ensure_ascii=False, separators=(",", ":"))
    catalog_json = json.dumps(TRANSLATIONS, ensure_ascii=False, separators=(",", ":"))
    language_options = "".join(
        f'<option value="{html.escape(language_locale)}"{" selected" if language_locale == locale else ""}>'
        f'{html.escape(language_name)}</option>'
        for language_locale, language_name in LANGUAGE_NAMES.items()
    )

    return f"""<!doctype html>
<html lang="{html.escape(locale)}">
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
  --panel-soft: #f8fafc;
  --canvas: #f4f6fa;
  --accent: #4f46e5;
  --accent-soft: #eef2ff;
  --focus: #818cf8;
  --shadow: 0 18px 50px rgba(15, 23, 42, .08);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
* {{ box-sizing: border-box; }}
body {{ margin: 0; color: var(--ink); background: var(--canvas); }}
main {{ max-width: 1480px; margin: 0 auto; padding: 34px 28px 56px; }}
header {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(240px, 420px); gap: 28px; align-items: end; margin-bottom: 24px; }}
.eyebrow {{ color: var(--accent); font-size: 11px; font-weight: 800; letter-spacing: .15em; text-transform: uppercase; }}
h1 {{ margin: 8px 0 10px; font-size: clamp(28px, 4vw, 46px); letter-spacing: -.045em; line-height: 1.04; }}
.summary {{ max-width: 790px; margin: 0; color: #475569; font-size: 16px; line-height: 1.55; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 8px; justify-content: flex-end; align-content: flex-end; }}
.chip {{ display: inline-flex; gap: 6px; align-items: baseline; max-width: 100%; border: 1px solid var(--line); border-radius: 10px; padding: 8px 10px; color: var(--ink); background: var(--panel); font: 11px ui-monospace, SFMono-Regular, Menlo, monospace; box-shadow: 0 4px 12px rgba(15,23,42,.03); overflow-wrap: anywhere; }}
.chip b {{ color: var(--muted); font-weight: 600; }}
.language-switch {{ display: inline-flex; align-items: center; gap: 8px; border: 1px solid var(--line); border-radius: 10px; padding: 5px 8px 5px 10px; color: var(--muted); background: var(--panel); font-size: 11px; box-shadow: 0 4px 12px rgba(15,23,42,.03); }}
.language-switch label {{ font-weight: 700; }}
.language-switch select {{ max-width: 120px; border: 0; color: var(--ink); background: transparent; font: 11px ui-sans-serif, system-ui, sans-serif; cursor: pointer; }}
.language-switch select:focus-visible {{ outline: 2px solid var(--focus); outline-offset: 2px; border-radius: 4px; }}
.layout {{ display: grid; grid-template-columns: minmax(0, 1fr) 350px; gap: 18px; align-items: start; }}
.panel {{ min-width: 0; background: var(--panel); border: 1px solid var(--line); border-radius: 18px; box-shadow: var(--shadow); overflow: hidden; }}
.graph-toolbar {{ display: flex; justify-content: space-between; gap: 18px; align-items: center; padding: 16px 18px; border-bottom: 1px solid var(--line); }}
.toolbar-kicker {{ margin-bottom: 4px; color: var(--accent); font-size: 10px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; }}
.graph-toolbar h2 {{ margin: 0; font-size: 17px; letter-spacing: -.015em; }}
.graph-toolbar p {{ margin: 5px 0 0; color: var(--muted); font-size: 12px; }}
.graph-controls {{ display: flex; align-items: center; gap: 5px; flex: 0 0 auto; }}
.control-button {{ min-width: 34px; height: 34px; border: 1px solid var(--line); border-radius: 9px; color: var(--ink); background: var(--panel); font: 700 13px ui-sans-serif, system-ui, sans-serif; cursor: pointer; }}
.control-button:hover {{ border-color: var(--focus); background: var(--accent-soft); color: var(--accent); }}
.control-button:focus-visible {{ outline: 3px solid rgba(129,140,248,.35); outline-offset: 2px; }}
.control-button.fit {{ padding: 0 10px; font-size: 12px; font-weight: 650; }}
.zoom-value {{ min-width: 48px; color: var(--muted); font: 11px ui-monospace, SFMono-Regular, Menlo, monospace; text-align: center; }}
.graph-stage {{ position: relative; height: 600px; overflow: hidden; touch-action: none; background-color: var(--panel-soft); background-image: radial-gradient(circle, rgba(148,163,184,.23) 1px, transparent 1px); background-size: 22px 22px; }}
.graph-stage::after {{ position: absolute; inset: 0; pointer-events: none; content: ""; background: linear-gradient(90deg, rgba(248,250,252,.8), transparent 12%, transparent 88%, rgba(248,250,252,.8)); }}
.graph-layout {{ width: 100%; height: 100%; }}
.graph-layout-vertical {{ display: none; }}
.graph-layout-vertical .graph {{ display: block; }}
.graph {{ display: block; width: 100%; height: 100%; }}
.edge {{ fill: none; stroke: #94a3b8; stroke-width: 2.2; }}
.edge.unknown {{ stroke: #b45309; stroke-dasharray: 7 7; }}
.edge-label {{ fill: #64748b; font-size: 12px; font-weight: 700; text-anchor: middle; paint-order: stroke; stroke: var(--panel-soft); stroke-width: 7px; stroke-linejoin: round; }}
.node-card {{ display: flex; width: 100%; height: 100%; flex-direction: column; gap: 7px; padding: 15px 16px; border: 2px solid var(--node-stroke); border-radius: 18px; color: var(--ink); background: var(--node-fill); font: inherit; text-align: left; box-shadow: 0 10px 22px rgba(15,23,42,.07); cursor: grab; overflow: hidden; }}
.node-card:hover {{ transform: translateY(-1px); box-shadow: 0 14px 28px rgba(15,23,42,.12); }}
.node-card:active {{ cursor: grabbing; }}
.node-card:focus-visible {{ outline: 3px solid rgba(129,140,248,.5); outline-offset: 3px; }}
.node.selected .node-card {{ box-shadow: 0 0 0 4px rgba(79,70,229,.14), 0 14px 28px rgba(15,23,42,.12); }}
.node-label {{ display: block; color: var(--ink); font-size: 15px; font-weight: 800; line-height: 1.2; overflow-wrap: anywhere; }}
.node-detail {{ display: -webkit-box; overflow: hidden; color: #475569; font-size: 11px; line-height: 1.35; -webkit-box-orient: vertical; -webkit-line-clamp: 2; }}
.node-kind {{ margin-top: auto; color: var(--muted); font: 10px ui-monospace, SFMono-Regular, Menlo, monospace; letter-spacing: .01em; }}
.side {{ display: grid; gap: 18px; position: sticky; top: 18px; min-width: 0; }}
.side section {{ padding: 19px; }}
.side h2, .side h3 {{ margin: 0 0 10px; font-size: 14px; letter-spacing: -.01em; }}
.side h3 {{ color: var(--accent); }}
.side p, .side li {{ color: #475569; font-size: 13px; line-height: 1.55; }}
.side ul {{ margin: 0; padding-left: 18px; }}
.side section + section {{ display: grid; gap: 18px; }}
.details {{ min-height: 210px; }}
.details h2 {{ color: var(--muted); font-size: 11px; letter-spacing: .08em; text-transform: uppercase; }}
.details h3 {{ margin-top: 4px; font-size: 18px; }}
.details .chip {{ margin: 2px 0 8px; background: var(--accent-soft); border-color: transparent; color: var(--accent); }}
.muted {{ color: var(--muted) !important; }}
code {{ color: #4338ca; font-size: 11px; word-break: break-word; }}
.evidence {{ padding-left: 16px; }}
.evidence li {{ margin: 8px 0; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 9px 16px; padding: 12px 18px 15px; border-top: 1px solid var(--line); }}
.legend span {{ display: inline-flex; gap: 7px; align-items: center; color: var(--muted); font-size: 11px; }}
.dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--dot); }}
@media (max-width: 1120px) {{
  main {{ padding: 26px 18px 42px; }}
  header {{ display: block; }}
  .chips {{ justify-content: flex-start; margin-top: 18px; }}
  .layout {{ grid-template-columns: 1fr; }}
  .side {{ position: static; }}
  .graph-toolbar {{ align-items: flex-start; flex-direction: column; }}
  .graph-controls {{ width: 100%; justify-content: flex-end; }}
  .graph-stage {{ height: clamp(420px, 52vw, 560px); }}
  .graph-layout-horizontal {{ display: none; }}
  .graph-layout-vertical {{ display: block; height: 100%; overflow: auto; }}
  .graph-layout-vertical .graph {{ height: auto; min-height: 100%; }}
}}
@media (prefers-color-scheme: dark) {{
  :root {{
    --ink: #e5e7eb;
    --muted: #94a3b8;
    --line: #273449;
    --panel: #111827;
    --panel-soft: #0f172a;
    --canvas: #0b1220;
    --accent-soft: #1e1b4b;
    --shadow: 0 18px 50px rgba(0,0,0,.2);
  }}
  .summary, .side p, .side li, .node-detail {{ color: #cbd5e1; }}
  .edge-label {{ stroke: var(--panel-soft); }}
  .graph-stage::after {{ background: linear-gradient(90deg, rgba(15,23,42,.8), transparent 12%, transparent 88%, rgba(15,23,42,.8)); }}
}}
</style>
</head>
<body>
<main>
  <header>
    <div>
      <div class="eyebrow">{html.escape(labels["show_me"])} · {html.escape(source_name)}</div>
      <h1>{html.escape(str(document["title"]))}</h1>
      <p class="summary">{html.escape(str(document.get("summary", "No summary recorded.")))}</p>
    </div>
    <div class="chips">
      {chips}
      <div class="language-switch">
        <label for="locale-switch" data-i18n-key="language">{html.escape(labels["language"])}</label>
        <select id="locale-switch" aria-label="{html.escape(labels["language"])}">{language_options}</select>
      </div>
    </div>
  </header>
  <div class="layout">
    <section class="panel">
      <div class="graph-toolbar">
        <div>
          <div class="toolbar-kicker" data-i18n-key="primary_path">{html.escape(labels["primary_path"])}</div>
          <h2 data-i18n-key="main_path">{html.escape(labels["main_path"])}</h2>
          <p data-graph-hint>{html.escape(graph_hint)}</p>
        </div>
        <div class="graph-controls" role="group" aria-label="{html.escape(labels["main_path"])}">
          <button class="control-button fit" type="button" data-graph-action="focus" data-i18n-key="focus_path">{html.escape(labels["focus_path"])}</button>
          <button class="control-button fit" type="button" data-graph-action="fit" data-i18n-key="fit_all">{html.escape(labels["fit_all"])}</button>
          <button class="control-button" type="button" data-graph-action="zoom-out" data-i18n-aria="zoom_out" aria-label="{html.escape(labels["zoom_out"])}">−</button>
          <span class="zoom-value" aria-live="polite">100%</span>
          <button class="control-button" type="button" data-graph-action="zoom-in" data-i18n-aria="zoom_in" aria-label="{html.escape(labels["zoom_in"])}">+</button>
        </div>
      </div>
      <div class="graph-stage">
        <div class="graph-layout graph-layout-horizontal">{graph_svg(document, "horizontal", labels)}</div>
        <div class="graph-layout graph-layout-vertical">{graph_svg(document, "vertical", labels)}</div>
      </div>
      <div class="legend">
        <span><i class="dot" style="--dot:#4f46e5"></i><span data-i18n-key="entry">{html.escape(labels["entry"])}</span></span>
        <span><i class="dot" style="--dot:#2563eb"></i><span data-i18n-key="primary">{html.escape(labels["primary"])}</span></span>
        <span><i class="dot" style="--dot:#16a34a"></i><span data-i18n-key="persistence">{html.escape(labels["persistence"])}</span></span>
        <span><i class="dot" style="--dot:#c2410c"></i><span data-i18n-key="external">{html.escape(labels["external"])}</span></span>
        <span><i class="dot" style="--dot:#7c3aed"></i><span data-i18n-key="changed">{html.escape(labels["changed"])}</span></span>
        <span><i class="dot" style="--dot:#b45309"></i><span data-i18n-key="unknown">{html.escape(labels["unknown"])}</span></span>
      </div>
    </section>
    <aside class="side">
      <section class="panel details" id="details">
        <h2 data-i18n-key="selected_node">{html.escape(labels["selected_node"])}</h2>
        <p class="muted" data-i18n-key="select_node">{html.escape(labels["select_node"])}</p>
      </section>
      <section class="panel">
        {section_markup}
        {questions_section}
        {next_steps_section}
      </section>
    </aside>
  </div>
</main>
<script>
const showMeDocument = {details_json(document)};
let uiLabels = {labels_json};
const localeCatalog = {catalog_json};
const nodes = new Map(showMeDocument.nodes.map(node => [String(node.id), node]));
const details = document.querySelector("#details");
const stage = document.querySelector(".graph-stage");
const zoomValue = document.querySelector(".zoom-value");
const localeSwitch = document.querySelector("#locale-switch");
const graphMedia = window.matchMedia("(max-width: 1120px)");
let svg = null;
let baseWidth = 0;
let baseHeight = 0;
let focusViewBox = {{x: 0, y: 0, w: 0, h: 0}};
let view = {{x: 0, y: 0, w: 0, h: 0}};
let pointer = null;
let selectedNode = null;

function setActiveGraph() {{
  svg = document.querySelector(graphMedia.matches ? ".graph-vertical" : ".graph-horizontal");
  baseWidth = Number(svg.dataset.graphWidth);
  baseHeight = Number(svg.dataset.graphHeight);
  focusViewBox = {{
    x: Number(svg.dataset.focusX),
    y: Number(svg.dataset.focusY),
    w: Number(svg.dataset.focusWidth),
    h: Number(svg.dataset.focusHeight)
  }};
  fitView();
}}

function clampView(next) {{
  const minimumWidth = baseWidth * 0.28;
  const minimumHeight = baseHeight * 0.28;
  const width = Math.min(baseWidth, Math.max(minimumWidth, next.w));
  const height = Math.min(baseHeight, Math.max(minimumHeight, next.h));
  return {{
    x: Math.min(Math.max(0, next.x), baseWidth - width),
    y: Math.min(Math.max(0, next.y), baseHeight - height),
    w: width,
    h: height
  }};
}}

function updateView() {{
  view = clampView(view);
  svg.setAttribute("viewBox", `${{view.x}} ${{view.y}} ${{view.w}} ${{view.h}}`);
  zoomValue.textContent = `${{Math.round((baseWidth / view.w) * 100)}}%`;
}}

function fitView() {{
  view = {{x: 0, y: 0, w: baseWidth, h: baseHeight}};
  updateView();
}}

function focusPath() {{
  const scale = graphMedia.matches ? 1 : 1.06;
  const width = focusViewBox.w / scale;
  const height = focusViewBox.h / scale;
  view = {{
    x: focusViewBox.x + (focusViewBox.w - width) / 2,
    y: focusViewBox.y + (focusViewBox.h - height) / 2,
    w: width,
    h: height
  }};
  updateView();
}}

function zoomAt(factor, clientX, clientY) {{
  const rect = svg.getBoundingClientRect();
  const localX = Math.max(0, Math.min(rect.width, clientX - rect.left));
  const localY = Math.max(0, Math.min(rect.height, clientY - rect.top));
  const anchorX = view.x + (localX / rect.width) * view.w;
  const anchorY = view.y + (localY / rect.height) * view.h;
  const width = view.w / factor;
  const height = view.h / factor;
  view = {{
    x: anchorX - ((anchorX - view.x) / view.w) * width,
    y: anchorY - ((anchorY - view.y) / view.h) * height,
    w: width,
    h: height
  }};
  updateView();
}}

function escapeHtml(value) {{
  return String(value ?? "").replace(/[&<>"']/g, character => ({{
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;"
  }}[character]));
}}

function updateLocale(locale) {{
  uiLabels = localeCatalog[locale] || localeCatalog.en;
  document.documentElement.lang = locale;
  localeSwitch.setAttribute("aria-label", uiLabels.language);
  document.querySelectorAll("[data-i18n-key]").forEach(element => {{
    const key = element.dataset.i18nKey;
    if (uiLabels[key]) element.textContent = uiLabels[key];
  }});
  document.querySelectorAll("[data-i18n-aria]").forEach(element => {{
    const key = element.dataset.i18nAria;
    if (uiLabels[key]) element.setAttribute("aria-label", uiLabels[key]);
  }});
  document.querySelectorAll("[data-scope-label]").forEach(element => {{
    const key = element.dataset.scopeLabel;
    if (uiLabels[key]) element.textContent = uiLabels[key];
  }});
  const viewValue = document.querySelector('[data-scope-value="view"]');
  const viewKey = `view_${{showMeDocument.view || "overview"}}`;
  if (viewValue && uiLabels[viewKey]) viewValue.textContent = uiLabels[viewKey];
  const count = showMeDocument.nodes.length;
  const countLabel = uiLabels.nodes.replace("{{count}}", count);
  const scrollHint = count > 8 ? `${{uiLabels.scroll_hint}} · ` : "";
  document.querySelector("[data-graph-hint]").textContent = `${{countLabel}} · ${{scrollHint}}${{uiLabels.navigation_hint}}`;
  document.querySelector(".graph-controls").setAttribute("aria-label", uiLabels.main_path);
  document.querySelectorAll(".node-kind").forEach(element => {{
    const kind = uiLabels[element.dataset.kind] || element.dataset.kind;
    const status = uiLabels[element.dataset.status] || element.dataset.status;
    element.textContent = `${{kind}} · ${{status}}`;
  }});
  if (selectedNode) renderDetails(selectedNode);
}}

function renderDetails(node) {{
  const evidence = (node.evidence || []).map(item => {{
    const location = item.line ? `${{escapeHtml(item.path)}}:${{escapeHtml(item.line)}}` : escapeHtml(item.path);
    const symbol = item.symbol ? ` · ${{escapeHtml(item.symbol)}}` : "";
    const note = item.note ? ` — ${{escapeHtml(item.note)}}` : "";
    return `<li><code>${{location}}${{symbol}}</code>${{note}}</li>`;
  }}).join("");
  const kind = uiLabels[node.kind] || node.kind || "logic";
  const status = uiLabels[node.status] || node.status || "supporting";
  details.innerHTML = `<h2>${{escapeHtml(uiLabels.selected_node)}}</h2><h3>${{escapeHtml(node.label || node.id)}}</h3>
    <p>${{escapeHtml(node.detail || uiLabels.no_responsibility)}}</p>
    <p><span class="chip">${{escapeHtml(kind)}} · ${{escapeHtml(status)}}</span></p>
    ${{evidence ? `<ul class="evidence">${{evidence}}</ul>` : `<p class="muted">${{escapeHtml(uiLabels.no_code_location)}}</p>`}}`;
}}
document.querySelectorAll(".node-card").forEach(element => {{
  const select = () => {{
    document.querySelectorAll(".node").forEach(item => item.classList.remove("selected"));
    element.closest(".node").classList.add("selected");
    selectedNode = nodes.get(element.dataset.nodeId) || {{}};
    renderDetails(selectedNode);
  }};
  element.addEventListener("click", select);
}});

localeSwitch.addEventListener("change", event => updateLocale(event.target.value));

document.querySelectorAll("[data-graph-action]").forEach(button => {{
  button.addEventListener("click", () => {{
    const action = button.dataset.graphAction;
    if (action === "fit") fitView();
    if (action === "focus") focusPath();
    if (action === "zoom-in") zoomAt(1.25, stage.clientWidth / 2, stage.clientHeight / 2);
    if (action === "zoom-out") zoomAt(0.8, stage.clientWidth / 2, stage.clientHeight / 2);
  }});
}});

stage.addEventListener("wheel", event => {{
  event.preventDefault();
  zoomAt(event.deltaY < 0 ? 1.12 : 0.89, event.clientX, event.clientY);
}}, {{passive: false}});

stage.addEventListener("pointerdown", event => {{
  if (event.target.closest(".node-card") || event.target.closest(".graph-controls")) return;
  pointer = {{x: event.clientX, y: event.clientY, view: {{...view}}}};
  stage.setPointerCapture(event.pointerId);
}});

stage.addEventListener("pointermove", event => {{
  if (!pointer) return;
  const rect = svg.getBoundingClientRect();
  const dx = (event.clientX - pointer.x) / rect.width * pointer.view.w;
  const dy = (event.clientY - pointer.y) / rect.height * pointer.view.h;
  view = {{
    x: pointer.view.x - dx,
    y: pointer.view.y - dy,
    w: pointer.view.w,
    h: pointer.view.h
  }};
  updateView();
}});

function releasePointer(event) {{
  if (!pointer) return;
  pointer = null;
  if (stage.hasPointerCapture(event.pointerId)) stage.releasePointerCapture(event.pointerId);
}}

stage.addEventListener("pointerup", releasePointer);
stage.addEventListener("pointercancel", releasePointer);
graphMedia.addEventListener("change", setActiveGraph);
setActiveGraph();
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
