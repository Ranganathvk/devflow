# Product specification — devflow

## Summary

**devflow** is a **public, production-quality, reusable AI engineering workflow framework** (not a customer application). It targets multiple coding agents and AGENTS.md-style tools (Codex, Claude Code, Cursor, Windsurf, Copilot, and future compatible agents) through a shared **core** plus thin **adapters**.

**Scope decision (agreed):** This repository’s authoritative product is **the framework only**. A prior draft in this file described a separate **post-deploy DevOps AI agent** product; that content is **superseded** and is **out of scope** for this repo unless reintroduced as an explicit, separate effort elsewhere.

## Product boundary

- **In scope:** Skills, templates, contracts, hooks, adapters, installer, examples, and documentation that enforce deterministic, bounded workflows across projects.
- **Out of scope (v1 of this SPEC):** Shipping a hosted or vertical “application” (SaaS, control plane product) as the deliverable of this framework repo.

## Core goal

Provide a **deterministic AI engineering operating system** that mitigates:

- Giant uncontrolled code generation  
- Context window overload and mega prompts  
- Architecture drift and horizontal “plan everything” passes  
- Markdown explosion and unreviewed AI output

The framework **enforces** disciplined workflows; the **human** remains architect, reviewer, decision maker, and code owner. **AI** acts as a bounded pair engineer and workflow executor.

## Design principles (locked)

1. **No mega prompts** — Split work into **bounded skills**; prefer small orchestrated workflows over monolithic skills.
2. **Vertical implementation only** — One feature end-to-end (not all DB, then all APIs, then all UI).
3. **Human code ownership** — Humans own merge quality (tests, PR, optional `/review` or a third-party review skill). `/implement` marks tasks done.
4. **Context rotation** — Broad phases use broad context; deep work uses **narrow, surgical** context; avoid unbounded chat history as the source of truth.
5. **Separate questions / research / design** — Do not mix speculative design with objective repo inspection. Preferred order is **Questions → Research → Design → Implementation**, but these are **optional modules per feature** (not a mandatory chain for every slice).
6. **Contract-based handoff** — Downstream steps consume **machine-readable compact contracts** (`.yaml`), not giant prior docs. Create a human-readable document when it adds distinct review/context value or the human requests it; do not mechanically pair a Markdown file with every contract.
7. **Short design docs** — Feature design docs stay **compact** (order of **~200 lines max** per doc).

## Locked workflow (slash commands)

**Stage 1 — Spec alignment**

- `/to-spec` — when a requirements / PRD document already exists
- `/grillme spec` — interview to refine SPEC. `/grillme hld` and `/grillme lld` propose only; `/system-hld` and `/design` own those files
- `/understand` — existing codebase when the change will be sliced or needs more than about 12 files; targeted investigation + PLAN
- `/change` — bug fix or one-task feature; one approval, then implement

**Stage 2 — System shape**

- `/system-hld`  
- `/slice`

**Stage 3 — Per vertical feature** (repeat per feature, e.g. `AUTH`)

- `/design <FEATURE>` — asks what to build; classifies `needs_db` / `needs_api` / `needs_tasks`; emits the feature contract + conditional DB/API artifacts. An approved understand plan is required only when the change will be sliced or the investigation needs more than about 12 files
- `/tasksplit <FEATURE>` — `TC-*` cases and, when a queue is warranted, `FEATURE:Cn`. One approval covers both
- `/implement` *(next queued task)* or `/implement <FEATURE>` *(lite or next for feature)* or `/implement <TASK_ID>`. Appends a lesson to `LEARNINGS.md` when something durable came up
- `/review` *(optional)* → `/security-review` *(optional)*

**Illustration (small):** `/change AUTH` — chat plan, explicit approval, implement.

**Illustration (standard):** `/design AUTH` → `/tasksplit AUTH` → `/implement` (repeat). Optional `/review` or a third-party review skill.

**Illustration (lite):** `/design AUTH` with `needs_tasks: false` → `/implement AUTH`. Optional review.

Deprecated for one release: `/tdd` (case step only; prefer `/tasksplit`), `/learn` (appends `LEARNINGS.md`; `/implement` does this when a lesson is durable).

Deprecated: `/feature-questions`, `/feature-research`, `/feature-design`, `/feature-db`, `/feature-api` — absorbed into `/design`.

## Repository layout (target)

```text
devflow/
  core/
    skills/
    templates/
    contracts/
    hooks/
    AGENTS.md
  adapters/
    codex/
    cursor/
    claude/
    windsurf/
    copilot/
  installer/
  examples/
```

- `**core/**` — Universal logic (skills, templates, contracts, hooks, `AGENTS.md`).  
- `**adapters/**` — Thin compatibility wrappers per agent/tooling.  
- `**installer/**` — Bootstrap so consumers attach the framework to **any** repo with minimal copy/paste.  
- `**examples/`** — Example usage.

### Authoritative skills (v1, agreed)

- **Canonical definitions** live only under `**core/skills/`**. Skill behavior and prose are **edited there**.  
- **Agent-specific skill directories** (for example `.cursor/skills/`) are **derived**: the **installer** or a documented **sync** step materializes them from `core/skills/` (copy, render, or equivalent). They are **not** a parallel source of truth to maintain by hand.  
- `**adapters/<agent>/`** describe how that agent **discovers** skills after sync (paths, naming, invocation conventions).

### Authoritative AGENTS.md (v1, agreed)

- **Canonical** framework agent guidance lives only in `**core/AGENTS.md`**. Edits happen there.  
- **Per-agent `AGENTS.md`** files (for example `**.cursor/AGENTS.md**`) are **derived** by the same **installer/sync** story as skills: they are **not** a second authoritative copy to drift independently.  
- `**adapters/<agent>/`** document where each tool expects `AGENTS.md` on disk after sync and any filename quirks.

### Authoritative templates, contracts, hooks (v1, agreed)

- `**core/templates/**` — **Canonical** boilerplate and doc templates. Any agent-local copies (for example under `.cursor/`) are **derived** via installer/sync, not a parallel edited source.  
- `**core/contracts/`** — **Canonical** contract **schemas**, **reference shapes**, and framework-owned samples that skills and tooling depend on. This is **not** the same path family as **per-project emitted** `*.contract.yaml` artifacts (for example `AUTH.contract.yaml`); those are **workflow outputs** in the consumer repo and are governed by the artifact pattern + installer layout, but **framework definitions** still originate in `core/contracts/`.  
- `**core/hooks/`** — **Canonical** hook scripts or manifests (summarize, contract emit, checkpoint, trim). Agent-specific hook registration paths are **derived** via installer/sync.  
- **Rule:** For all of the above, **edit in `core/`**; **installer/sync** materializes agent-specific locations documented under `**adapters/<agent>/`**.

## Skill design rules

Each skill is **modular and reusable** and defines at minimum:

- Outcome; when to invoke  
- Inputs and outputs, including the contract shape  
- Gates, done-when conditions, and when to stop and ask  
- The next command; shared rules live in `core/AGENTS.md`

Do **not** author giant monolithic skills.

## Artifact pattern

Major workflows emit the compact contract needed for reliable downstream handoff. A human-readable document is retained when it adds design rationale, evidence, or a review surface that the contract does not capture.

| Workflow output | Default policy |
| --- | --- |
| `SPEC.md` | Human-owned source of product intent; not replaced by generated YAML |
| Feature/design contract | Durable structured state and downstream handoff |
| HLD/slice/design/understand narrative | Retain when it provides distinct context or human review value |
| TDD/task Markdown | Optional projection; contract is sufficient by default |
| Review report | Chat by default; persist the report/contract pair only when requested |
| DB/API documents | Conditional, when the feature design warrants separate review |


## Context strategy

Downstream skills must **not** require loading entire prior narrative outputs.

- **Good:** e.g. `/design` emits `_DB.contract.yaml` only when `delivery.needs_db: true`; downstream reads `<FEATURE>.contract.yaml` + compact DB contract.
- **Bad:** separate mega-skills chain or full HLD prose in every handoff.

## Implementation rules

- `**/implement`** — Exactly **one bounded task**; no unrelated files; no speculative abstractions; obey architecture rules; **stop** after bounded completion.  
- `**/tasksplit`** — Produces **dependency-ordered** task units (e.g. `AUTH:C1`, `AUTH:C2`, `AUTH:C3`).

## Subagents and hooks

Subagents (e.g. HLD, slice, risk, research) are allowed where they reduce risk or specialize work. **Hooks** must only: summarize, generate contracts, checkpoint state, trim context — **never** to bloat context.

## Reuse and installer

The framework must be **reusable across projects** with **low duplication**; the **installer/bootstrap** story is a first-class requirement so teams attach the framework **cleanly** to arbitrary repos.

### Consumer repository layout (v1, agreed)

- **Attached repos** use a **configurable** top-level **context directory** for **human-owned durable workflow state** (default **`artifacts/`**; at minimum `artifacts/SPEC.md`; optional companions such as `artifacts/PROJECT_STATE.md`).
- **Override:** set environment variable **`DEVFLOW_CONTEXT_DIR`**, or repo-root **`devflow.context.yaml`** (`context_dir: your-folder`). Installers seed the manifest when missing.
- The **installer** creates the context directory when missing and may seed starter files; skills default to paths under **`artifacts/`** — substitute your resolved name when it differs.
- **Per-project emitted** artifacts (for example `*.contract.yaml`, feature design stubs) use locations **defined by the emitting skills** — often under the context directory or a documented subfolder.

### Durable SPEC path (v1, agreed)

- The **only authoritative product specification** in an attached repo (including this framework repo when dogfooding) is **`<context-dir>/SPEC.md`** (default **`artifacts/SPEC.md`**). Skills that require “the SPEC” **read and update this path** unless a skill explicitly documents a rare, scoped exception.  
- **No root-level `spec.md` (agreed):** This framework repo **does not** keep a second spec-shaped file at the repository root. `**README.md`** is the **primary** entry for humans and **must** link to `**artifacts/SPEC.md`** for the full product specification. Any historical root `**spec.md**` is **removed** once that link exists (same rule for other attached repos that adopt this framework: avoid duplicate root specs).

## Bootstrap sequence (agreed first increment)

Build **incrementally**; do not generate the entire framework in one shot. Initial milestone:

1. Repo skeleton matching the layout above (as applicable).
2. `core/AGENTS.md`.
3. First foundational templates.
4. **Stop and wait** for the next guided increment.

## Success criteria (v1 framework)

- A new team can follow the **locked workflow** using repo-local skills/contracts without mega-prompts or horizontal whole-system planning.  
- **Vertical** feature delivery is the default path; artifacts and contracts are **consumable** by the next stage without re-loading full chat.  
- **Adapters** allow the same core behaviors to be invoked from **more than one** supported agent class without forking core logic.

## Known tricky parts

- Keeping skills **small** yet **composable** without exploding the number of files.  
- **Contract schema** stability so downstream automation does not churn unnecessarily.  
- **Installer** ergonomics across OSes and agent products without brittle paths.

## Open items (TBD in implementation)

- Exact contract YAML schemas per artifact type.  
- Which slash commands are implemented first after bootstrap.  
- Adapter surface per tool (Cursor vs Windsurf vs Copilot, etc.).

---

*Version:* framework SPEC; DevOps-agent draft superseded (**A — Framework only**); authoritative `**core/`** tree with agent-local mirrors **derived** via installer/sync (**A** ×3); consumer `**artifacts/`** anchor (**A**); durable SPEC **only** `**artifacts/SPEC.md`**; **no root `spec.md`** — `**README.md**` links here (**A**, 2026-05-13).