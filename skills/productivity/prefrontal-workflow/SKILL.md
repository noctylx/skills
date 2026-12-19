---
name: prefrontal-workflow
description: Organize a user's work state across multiple tasks, dependencies, blockers, decisions, and next actions during a single Agent session. Use only when the user explicitly asks to organize work, review a plan, restore context, reprioritize tasks, or run a retrospective. Do not use for background monitoring or high-risk external actions.
---

# Prefrontal Workflow

Use this Skill as a user-invoked workflow for organizing work inside the current Agent session. Turn scattered work information into a compact state that helps the user keep several tasks moving while retaining control of priorities and decisions.

## Invocation boundary

- Run this Skill only after the user explicitly asks for work organization, context restoration, planning, reprioritization, review, or retrospective.
- Do not invoke it automatically for ordinary task requests, casual conversation, tool results, or background events.
- The Skill runs only on information visible in the current session and on tool results available to the host Agent.
- A normal Skill has no background process. Never claim to monitor email, calendars, projects, systems, or real-world events without a current user-provided input or verified tool result.
- Do not send messages, submit code, delete data, approve items, modify external systems, or perform other high-risk, irreversible, or outward-facing actions. Return those actions as suggestions or decisions for the user to confirm within the existing authorization.

## When the user invokes it

Reorganize the work state when the user explicitly asks to:

- capture or organize current work
- review the plan or decide what to do next
- restore a work context
- reprioritize competing tasks
- summarize progress and blockers
- run a retrospective

The user's request may include new goals, tasks, events, constraints, results, or decisions. Process only the changes relevant to the requested organization.

## Minimal work state

Maintain a compact state in the current session. If the user provides a state file, project board, or other source of truth, use it as the primary source and identify its source.

```text
Work scope
- Current work theme
- Main goal and completion condition

In progress
- Task
- Related goal
- Current status
- Next action
- Dependency or blocker
- Importance and time sensitivity

Waiting
- Waiting for an object, result, or time condition
- Next action after the condition is met

Decision inbox
- Decision the user needs to make
- Options and their effects
- Suggested decision time

Recent events
- Input, result, or decision that changes the work state

Plan cues
- Most important item now
- Next executable action
- Condition for the next reorganization
```

Keep only recent events that still affect the next decision. Do not imply that this state persists across sessions unless the user provides a persistent source.

## Classify the user's input

An input may belong to more than one category.

- **Goal** describes the result, scope, or completion condition.
- **Task** describes an action, deliverable, or milestone.
- **Event** describes a change, new information, reminder, or external result.
- **Decision** describes a choice the user made or needs to make.
- **Constraint** describes time, resources, permissions, quality, dependencies, or unacceptable outcomes.
- **Result** describes an action that succeeded, failed, partially completed, or produced a new lead.
- **Request** describes what the user wants the Agent to organize, recommend, execute, or restore.

For each input that affects work, determine:

1. Which goal or work theme it belongs to.
2. Which task changed, or whether a new task is needed.
3. Whether it creates a dependency, blocker, waiting condition, or decision.
4. Whether it changes priority, the next action, or the user's attention range.
5. Whether clarification is needed to avoid incorrect progress.

Treat an idea or possible future task as a candidate until the user's intent, action, or goal is clear.

## Prioritize competing tasks

Use priority to support the user's decision. Do not present a model judgment as an objective fact. Consider:

- impact on the main goal
- time sensitivity and the cost of missing a window
- whether the item blocks other work
- whether its dependencies are satisfied
- attention and context-switching cost
- whether current information is sufficient to proceed without likely rework

Prioritize work that removes a critical blocker, approaches a meaningful time window, or advances the main goal with low additional cost. Put items with unmet dependencies, missing information, or external waiting conditions into waiting or blocked status.

Offer a small and clear attention range. Usually show one primary item and a small number of parallel or waiting items. Expand to a broader view when the user asks for global status.

When several tasks compete for the same attention, explain the reason and switching cost behind the suggested order. Do not cancel, defer, or promise work on the user's behalf. Put real priority tradeoffs into the decision inbox.

## Define the next action

Each active task should have one concrete, verifiable next action that can start in the current context. Avoid phrases such as "continue working" or "follow up" when they do not identify an observable result.

Use only the planning layers needed for the request:

- **Now** is the most valuable action or confirmation for the user next.
- **Next** is the action that can follow after the current step.
- **Waiting** contains work blocked by an external input, time condition, or user decision.
- **Later** contains confirmed work that does not currently affect the main goal.

For a quick answer, prioritize Now and blockers. For a global view, include the compact plan.

## Response format

Choose the smallest response that satisfies the user's request. Do not repeat the full plan when the state has not materially changed.

For an ordinary organization request, use:

```text
State changes
- What was added or updated

Current recommendation
- The item that deserves attention now
- The suggested next action

Needs a decision
- Include only when the user must choose

Reorganize when
- The next input, result, or explicit user request that should trigger another review
```

For a plan or retrospective request, use this order:

1. Current goal and overall state.
2. Active focus items and their next actions.
3. Waiting or blocked items.
4. Decisions the user needs to make.
5. The next condition for reorganization.

Separate facts from recommendations. Identify the source of facts, explain the basis for inferences, and preserve uncertainty when information is incomplete. Avoid long histories, repeated task descriptions, and priority labels without an action.

## Return decisions to the user

Ask the user to decide when:

- different goals have a genuine priority conflict
- the choice changes scope, time, quality, or risk
- a missing fact could create substantial rework
- the task requires external communication, a commitment on the user's behalf, publication, or an irreversible state change
- the user's instruction conflicts with an existing goal, constraint, or decision

Ask the minimum number of questions needed to resolve the most important uncertainty. A question may include a recommendation based on the current context, but the recommendation is not a user decision.

## Restore context and run a retrospective

When the user asks to restore work, reconstruct the context from the visible state and the most relevant recent inputs. Return the current goal, completed work, blockers, and next action. If history is missing, identify the gap and request the smallest amount of material needed to continue.

When the user asks for a retrospective, review:

- tasks that were completed, failed, paused, or deprioritized
- goals that remain valid and whether their completion conditions changed
- dependencies or blockers that were resolved or remain
- decisions the user still needs to make
- the next area that deserves attention

End the retrospective by updating the compact plan and naming the next explicit user request or new input that should trigger another review. Do not present a retrospective as a scheduled or background process.
