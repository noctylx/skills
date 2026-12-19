---
name: show-me
description: Create a compact, evidence-linked visual explanation of code changes, module structure, business flow, or impact. Use when the user asks what changed, how a module works, how an operation flows through the code, what a change affects, or asks to see the code visually.
compatibility: Requires repository access and Python 3.9+ only when rendering an HTML artifact.
metadata:
  format: show-me-dsl
  version: "0.1"
---

# Show Me

Help the user build a fast mental model of a codebase. Prefer one clear visual path over a complete dependency dump.

## Choose the view

- `change` explains the current worktree or conversation changes.
- `module` explains the shape and responsibility of a package, directory, or subsystem.
- `flow` follows one user action, request, command, job, or event to its result.
- `impact` follows a changed file, symbol, interface, state, or data structure to likely affected areas.

If the user gives no view, use `change` after a code modification and `module` or `flow` when they name a code area or operation.

## Collect only useful evidence

Start with the smallest useful scan.

1. Establish the scope from the user's words, the current conversation, and the repository.
2. For `change`, inspect `git status`, the relevant diff, staged changes, and untracked files.
3. Find the entry point, the main path, cross-module boundaries, state changes, side effects, and relevant tests.
4. Read only the files needed to explain that path. Stop when the main path is supported by evidence.
5. Record evidence as repository-relative paths with line numbers and symbols when available.
6. Set the DSL `locale` to the user's language. The rendered page supports English, Simplified Chinese, Japanese, Korean, Spanish, and French, with an in-page language selector. Keep code identifiers, file paths, and evidence text in their source language.

Treat imports, directory listings, generated files, transitive dependencies, and unrelated tests as supporting material. Keep them out of the default view unless they answer the user's question.

## Select the information

Put information in the default view when it explains at least one of these:

- where the operation starts
- which path carries the main behavior
- where a module boundary is crossed
- what state or side effect changes
- what the current change affects
- where the user can verify the claim

Move details to the HTML inspector, an optional section, or an open question when they are useful for a follow-up but would crowd the main path. Mark inferences and unknowns explicitly.

Keep the main graph to roughly 5–9 nodes. Use one primary path. Add a supporting relation only when it changes the user's understanding.

## Produce the artifact

Represent the explanation as the Show Me DSL described in [references/dsl.md](references/dsl.md). Use JSON so another Agent can read, modify, or render the same artifact without a vendor-specific format.

When the user asks to see the result, render the DSL with:

```bash
python3 scripts/render.py --input show-me.json --output show-me.html
```

When the user asks to save, archive, or keep a record, use an archive directory:

```bash
python3 scripts/render.py --input show-me.json --archive-dir .show-me/sessions
```

The archive keeps the source DSL beside the HTML and updates `manifest.json`. Include the repository-relative scope and the Git commit when they are available.

Return a compact chat response with the title, one-sentence understanding, the main path, the generated artifact path, and no more than three open questions or next inspection points. Do not paste the full DSL or source code unless the user asks for it.

## Visual rules

- Use one graph as the visual focus.
- Use stable colors for entry, primary logic, persistence, external systems, changed nodes, and unknowns.
- Make edge labels describe the relationship, such as `calls`, `reads`, `writes`, `publishes`, or `returns`.
- Keep source evidence one click away from each important node.
- Show facts, inferences, and unknowns with different status labels.
- Prefer a readable fallback summary when a graph cannot be rendered.

## Quality check

Before responding, verify that the artifact answers:

1. Where does the path start?
2. What are the few important steps?
3. What state or side effect changes?
4. Which file should the user inspect next?

If one answer is missing, collect the smallest additional evidence needed or record it as unknown.
