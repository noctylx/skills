# Show Me DSL

The Show Me DSL is a small JSON document that separates code understanding from presentation. Agents produce the document, and the renderer turns it into a self-contained HTML artifact.

## Document shape

```json
{
  "version": "0.1",
  "locale": "zh-CN",
  "view": "flow",
  "title": "Save state flow",
  "summary": "The renderer sends a state update to the server, which validates and persists it.",
  "scope": {
    "repository": "praefra",
    "path": "server/internal/workstate",
    "commit": "abc1234",
    "generated_at": "2026-12-20T12:00:00+08:00"
  },
  "nodes": [],
  "edges": [],
  "sections": [],
  "open_questions": [],
  "next_steps": []
}
```

`locale` controls the renderer's initial interface language. The built-in languages are `en`, `zh-CN`, `ja`, `ko`, `es`, and `fr`. The page also includes a language selector for switching languages after rendering. The renderer keeps source labels, evidence paths, section titles, and user-authored notes as provided.

## Nodes

Each node should explain one meaningful step or boundary.

```json
{
  "id": "update-handler",
  "label": "Update handler",
  "kind": "logic",
  "status": "primary",
  "detail": "Accepts the request and delegates the state mutation.",
  "evidence": [
    {
      "path": "server/internal/workstate/http.go",
      "line": 42,
      "symbol": "handleUpdate"
    }
  ]
}
```

Use these `kind` values when they fit:

- `entry` for a user action, route, command, or event entry
- `logic` for application or domain behavior
- `data` for a model, state, or data transformation
- `persistence` for a database, file, cache, or repository
- `external` for a third-party or out-of-process system
- `test` for a test or verification point
- `unknown` for a meaningful unresolved point

Use these `status` values:

- `primary` for the main path
- `supporting` for a useful secondary node
- `changed` for a node touched by the current change
- `external` for an external boundary
- `unknown` for an inferred or unresolved node

## Edges

Edges connect nodes and state the relationship.

```json
{
  "from": "update-handler",
  "to": "state-service",
  "label": "calls",
  "status": "primary",
  "evidence": [
    {
      "path": "server/internal/workstate/http.go",
      "line": 48,
      "symbol": "handleUpdate"
    }
  ]
}
```

Use a short verb for `label`. Common values include `calls`, `reads`, `writes`, `publishes`, `consumes`, `returns`, `renders`, and `tests`.

## Sections

Sections hold compact information that belongs beside the graph.

```json
{
  "title": "Current change",
  "items": [
    "The handler now validates the workspace identifier before mutation.",
    "The existing state test covers the successful update path."
  ]
}
```

Use sections for change summaries, impact summaries, state transitions, or verification notes. Keep each item short.

## Evidence

Evidence is optional on a node or edge, but every important claim should have it.

```json
{
  "path": "relative/path/to/file.ts",
  "line": 18,
  "symbol": "functionName",
  "note": "Registers the route"
}
```

Use repository-relative paths. Use `line` when the location is known. Use `note` for a short reason when the symbol name is not enough.

## Uncertainty and archive metadata

Use `open_questions` for unresolved behavior. Do not hide uncertainty inside a node description.

```json
{
  "open_questions": [
    "The retry behavior after a persistence error is not visible in the inspected path."
  ],
  "next_steps": [
    "Inspect the repository adapter before changing transaction behavior."
  ]
}
```

The renderer accepts additional fields and preserves them in the embedded document, but the fields above are the stable interchange surface. Keep the DSL compact so it can be handed to another Agent without replaying the whole repository scan.
