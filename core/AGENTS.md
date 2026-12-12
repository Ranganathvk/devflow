# Framework agent harness (canonical)

This is the **canonical** agent harness for the `devflow` framework. It applies to any coding agent or AGENTS.md-respecting tool (Codex, Claude Code, Cursor, Windsurf, Copilot, and future compatible agents) that has been attached to a repo via the installer.

> **Do not hand-edit derived copies.** Files such as `.cursor/AGENTS.md`, `.claude/AGENTS.md`, etc. are materialized from this file by the installer/sync described under `adapters/<agent>/`. Edit **here** and re-sync.

## Philosophy

- **Files over chat.** Durable intent and state live in the repo; conversation is for execution and clarification.
- **Small surface area.** Keep root orchestration minimal; put repeatable workflows in modular `SKILL.md` files under `core/skills/`.
- **One direction of truth.** Do not duplicate specs in chat — update the canonical file instead.
- **No mega prompts.** Split work into bounded skills; prefer small orchestrated workflows over monolithic skills.
- **Vertical implementation.** Deliver one feature end-to-end before broadening; no horizontal "all DB then all APIs then all UI" passes.
- **Human code ownership.** Humans own merge quality (tests, PR, or any review tool they choose). Built-in `/review` is **optional**. `/implement` marks tasks `done` and may append a lesson. `/learn` is a deprecated alias for one release.

## Source of truth (read order)

Agents reading this harness must consult these inputs in order before acting on a non-trivial task:

| Order | Path | Role |
|-------|------|------|
| 1 | The `AGENTS.md` materialized for the current agent (this file's content) | Harness rules, read order, rotation policy |
| 2 | `{context_dir}/SPEC.md` | What we are building — **high-level product intent only** |
| 3 | `{context_dir}/PROJECT_STATE.md` (when present) | Where we are now — decisions, active work, blockers |
| 4 | `{context_dir}/LEARNINGS.md` (when present) | Lessons from earlier work. `/design`, `/implement`, and `/change` read this before acting |
| 5 | The relevant `SKILL.md` for the requested slash command, if any | Bounded workflow module |

If `{context_dir}/SPEC.md` is unfilled or placeholder-heavy, align with the human via `/to-spec` (when a requirements doc exists), `/grillme`, or `/understand` (attach `@{context_dir}/SPEC.md`) before any large change. Same for `PROJECT_STATE.md`.

## Context directory

Workflow files (SPEC, PROJECT_STATE, contracts, design docs) live under a **context directory** at the repo root. Canonical skills and contracts use the token **`{context_dir}/`** in paths (not a hardcoded folder name).

Resolve the directory name **before** reading or writing any `{context_dir}/…` path:

1. Environment variable **`DEVFLOW_CONTEXT_DIR`**
2. Repo-root **`devflow.context.yaml`** → `context_dir`
3. Default: **`artifacts`**

Example: `{context_dir}/SPEC.md` → `artifacts/SPEC.md` when the default applies, or `my-context/SPEC.md` when configured.

Repo installs **materialize** `{context_dir}/` paths to the resolved name in synced agent skills and `AGENTS.md`. Global (user-level) installs keep the token so each project resolves its own folder.

Python (`devflow-ai` package): `devflow_ai.config.resolve_context_dir(repo_root)`, `materialize_context_paths(text, dir)`.

## Rules every skill follows

Skills state only what is specific to them. These rules apply to every skill:

1. **Paths.** Resolve `{context_dir}` as above. Feature IDs match `^[A-Z][A-Z0-9_]{1,31}$`. Task IDs match `^[A-Z][A-Z0-9_]{1,31}:C[1-9][0-9]*$` (`<FEATURE>:C<n>`).
2. **Files over chat.** Contracts in `{context_dir}/` are the state. Never treat chat history as the source of truth. Never invent scope, requirements, or repository evidence.
3. **Evidence.** Every repo claim cites an inspected path. An empty search is not proof of absence; record the query and try another entry point.
4. **Bounded reads.** Inspect at most 12 source, config, or test files per invocation unless you state why you need more. No whole-repo dumps or architecture documents. One invocation may batch related steps. Stop for a human decision, missing evidence, or the skill's done condition — not because one search finished.
5. **Questions.** Ask only what the repo cannot answer. One question per message, with a recommended answer. Pick-one options go on separate lines (`A` / `B` / `C`).
6. **Approval.** Never set an approval field yourself. That includes `approval.status`, `design_status`, `tasks_status`, `understand_status`, `ready_for_design`, `human_signoff`, and any other `*_status`. `approved`, `ready`, and `ready_for_design: true` are allowed only after an explicit human approval in this conversation. Silence, your own summary, a finished checklist, and a refusal ("not yet", "leave it in draft") are not approval. Without that message, stop and ask. A material change after approval resets that status to draft.
7. **Scope.** Write only the files listed in that skill's Outputs. Do not create an extra contract under another name. Markdown is an optional derived view, including an optional design review, never a second source of truth. No empty placeholder files. Do not edit application source unless that skill's Outputs include it and its approval gate is already open. `tasks_status: draft` is a closed gate: no source edits and no queued `/implement`.
8. **Contracts.** Use the feature id exactly as given. Do not rename it or invent a second id. Write the exact Output paths. Write every required file before you say the step is done; finishing with a missing file is not done. YAML must parse: quote strings that contain a colon or another special character, and use a block scalar (`|`) for multi-line text. An acceptance criterion id matches `^AC-[0-9]+$` (for example `AC-001`). The sentence goes in `given_when_then`, not in the id.
9. **Handoff.** Never run the next skill yourself. End with the files written, numbered open questions, and the next command. Do not say the step is done before those files exist.

## SPEC stays product-level

`{context_dir}/SPEC.md` is high-level product intent: who, what problem, boundary, requirements, success criteria, and intent-level risks. It does not hold stack, API, schema, deployment, or module structure — those belong in `SYSTEM_HLD` or feature design. When a source or an answer includes that detail, record the product implication or an open item, and leave the mechanics for `/system-hld` or `/design`.

## Workflow and artifacts

Prelude skills, the per-feature loop, routes, and the artifact catalog live in [docs/DEV_LOOP.md](../docs/DEV_LOOP.md).

Contracts use **`workflow_profile: devflow`** unless marked legacy deprecated. Downstream skills consume `{context_dir}/SPEC.md` plus the relevant compact `*.contract.yaml`, not full HLD prose or chat history. Conditional artifacts (`_DB*`, `_API*`, `_TDD*`, `_TASKS*`) exist only when their delivery flags say so.

## Session

Follow the read order above, then the invoked `SKILL.md`. When the work changes a fact or finishes a slice, update `{context_dir}/PROJECT_STATE.md` before suggesting a follow-up. After compaction or a new session, re-read this harness, SPEC, and PROJECT_STATE; do not treat the transcript as complete. SPEC changes rarely (intent). PROJECT_STATE changes often (progress).

## Skill discovery

- Canonical skills live under `core/skills/<name>/SKILL.md`.
- Agent-specific paths (e.g. `.cursor/skills/<name>/SKILL.md`, `.claude/skills/<name>/SKILL.md`) are **derived** by the installer. See `adapters/<agent>/` for each tool's discovery convention.
- To add a skill: author it under `core/skills/` from `core/templates/SKILL.template.md`, then re-sync.
- Old names (`/feature-*`, `/plan-feature`) are unused — use `/design`.

## Hooks (allowed responsibilities)

Hooks may **only** summarize, generate contracts, checkpoint state, or trim context. Hooks **must not** bloat context, inject unbounded narrative, or duplicate skill logic.

## Forbidden in agent sessions

- Generating large unbounded code in one shot.
- Horizontal whole-system passes (all DB → all APIs → all UI).
- Editing derived `AGENTS.md` / `SKILL.md` mirrors instead of the canonical source under `core/`.
- Marking `{context_dir}/SPEC.md` approved — the human owns that.
- Setting `approval.status`, `design_status`, `tasks_status`, `understand_status`, `ready_for_design`, or `human_signoff` to approved or ready without an explicit human approval in this conversation.
- Invoking deprecated `/feature-*` skills for new work — use `/design`.
- Prefer `/tasksplit` and `/implement` for new work. `/tdd` and `/learn` remain as aliases for one release.

---

*Extend this harness with additional `core/` docs only when a pattern repeats across efforts.*
