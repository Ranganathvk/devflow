---
name: implement
description: >-
  Execute one bounded implementation unit. /implement (no args) or /implement FEATURE
  pops the next pending task from an approved TASKS queue. /implement TASK_ID does that
  task. /implement FEATURE is lite (whole feature) only when there is no approved task
  queue. Marks the task done on success. Review is optional.
---

# /implement [<TASK_ID | FEATURE>] — Bounded execution

## Purpose

Implement **one** bounded chunk.

| Invoke | Behavior |
|--------|----------|
| `/implement` | Next pending task on the **one** approved `*_TASKS.contract.yaml` |
| `/implement <FEATURE>:C<n>` | That task row |
| `/implement <FEATURE>` | Next pending task **if** an approved tasks queue exists; otherwise **lite** whole-feature implement |

On success in **task/queue** mode, mark the task **`done`** and set **`current_task: null`**. `/review` is optional. When something durable came up, append it to `{context_dir}/LEARNINGS.md`.

## When to invoke

- After `tasks_status: approved` (and `design_status: approved`) when a queue exists.
- After `/design` with `needs_tasks: false` and no task queue — lite `/implement <FEATURE>`.
- One invocation = one task **or** one lite feature.

## Inputs

- **Required (all modes):** `{context_dir}/SPEC.md`.
- **Read when present:** `{context_dir}/LEARNINGS.md`, so earlier lessons change this work.
- **Required (task/queue):** `{context_dir}/<FEATURE>_TASKS.contract.yaml` with `tasks_status: approved`, and `{context_dir}/<FEATURE>.contract.yaml` for the design gates.
- **Required (lite):** `{context_dir}/<FEATURE>.contract.yaml`.
- **Optional:** `{context_dir}/<FEATURE>_TDD.contract.yaml`, `{context_dir}/SYSTEM_HLD.contract.yaml`, `{context_dir}/FEATURE_SLICES.contract.yaml`, `{context_dir}/PROJECT_STATE.md`.
- **Checks:** the `checks` list in repo-root `devflow.context.yaml`, run in order.
- **Forbidden:** Inventing requirements from chat history alone.

## Queue discovery (`/implement` with no argument)

1. Collect `*_TASKS.contract.yaml` with `tasks_status: approved`.
2. **0** → stop: `/design` → `/tasksplit` (or `/implement <FEATURE>` lite if `needs_tasks: false`).
3. **1** → use that `feature_id`.
4. **>1** → stop; pass `/implement <FEATURE>` or `/implement <TASK_ID>`.

## Workflow

1. **Parse argument:**
   - None → queue-next (discovery above).
   - `^([A-Z][A-Z0-9_]{1,31}):C[1-9][0-9]*$` → **task mode**.
   - `^[A-Z][A-Z0-9_]{1,31}$` → a TASKS file with `tasks_status: draft` → **stop**. An approved queue → **queue-next for FEATURE**. No queue file → **lite mode**.
   - Otherwise stop with format hint.
2. **Gates (task/queue):** stop when `tasks_status` is not already `approved`. No source edits, no `in_progress` or `done`, and do not set `tasks_status: approved` yourself. On `{context_dir}/<FEATURE>.contract.yaml`, `design_status: approved` and `design.compatibility.blocking` must not be true.
3. **In-flight:** if `current_task` is `in_progress` → **resume that task**. Do not wait for review.
4. **Else (queue-next):** pick `pending` with `depends_on` satisfied; use `ordered_sequence` when present.
5. **Task mode:** load the named row; enforce `depends_on`; scope-lock.
6. **Lite mode:** only when no tasks file exists. A draft queue is not lite. Use `in_scope` and delivery flags from the feature contract (slice row if present). If `needs_tasks: true` and an approved queue exists, do **not** lite — use queue-next instead. If `needs_tasks: true` and no queue, stop and suggest `/tasksplit`. Stop if `design.compatibility.blocking` is true.
7. Bind `current_task` and `in_progress` in task/queue modes.
8. Implement the smallest change set for that scope.
9. Run the configured checks. If `checks` is missing or empty, the human must waive checks in this conversation or the work stays unfinished. If a check fails, leave `in_progress` and **stop**.
10. **Task/queue success:** `status: done`, `current_task: null`.
11. **Lessons:** when something durable came up, append 1–3 bullets to `{context_dir}/LEARNINGS.md` under `## <YYYY-MM-DD> — <TASK_ID>` (lite: `## <YYYY-MM-DD> — <FEATURE>`). Append only. Lessons must be grounded in the task, the diff, or a review artifact. Skip the append when nothing durable came up.
12. **Chat:** task or feature id, paths, checks, and the remaining pending count. If pending remain → **`/implement`** (or `/implement <FEATURE>`). Review is optional.

## Outputs

| Path | Change | Notes |
|------|--------|-------|
| Source and test files | As required | Scope-locked |
| `{context_dir}/<FEATURE>_TASKS.contract.yaml` | Task/queue status | `done` and clear `current_task` on success |
| `{context_dir}/LEARNINGS.md` | Append only | When a durable lesson came up |
| `{context_dir}/PROJECT_STATE.md` | Optional | If present or requested |

Do not edit the feature, TDD, or slice contracts. Queue status fields on the tasks contract are allowed.

Do not write `{context_dir}/<FEATURE>_C<n>_LEARN.contract.yaml`.

## Failure handling

- Missing approval or `design.compatibility.blocking: true` → stop and name the gate.
- Empty queue → the feature is complete, or suggest `/tasksplit`.
- Invalid id → accepted formats are above.
- Scope mismatch → stop for a split or a scope decision.
- Failed checks, or no checks and no waiver → leave `in_progress` and re-run `/implement` to resume.

## Forbidden

- Multiple tasks/features in one run.
- Source edits, or a task `done`, while `tasks_status` is `draft`.
- Drive-by refactors outside scoped files.
- Rewriting earlier dated sections of `{context_dir}/LEARNINGS.md`.

## Done when

- Exactly one bounded unit ran.
- In task/queue mode the task is `done` after green checks, or after an explicit waiver when no checks are configured.
- Chat continues with `/implement` when pending tasks remain.

## Guidance

Run `checks` from `devflow.context.yaml` before marking the task done. An empty `checks` list needs a human waiver in this conversation. Append a lesson only when the task, the diff, or a review artifact supports it.
