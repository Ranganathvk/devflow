# Dev Loop

Canonical workflow for **devflow**. One loop for all projects — optional prelude skills depend on **repo state**, not a workflow category.

Doc index: [README.md](README.md). Install: [GETTING_STARTED.md](GETTING_STARTED.md).

## Overview

```text
Optional prelude (pick what you need):
  /to-spec | /grillme | /understand | /improve-code-architecture | /system-hld | /slice

Core loop (per feature):
  /design <FEATURE> → /tdd → /tasksplit → /implement
```

```mermaid
flowchart TB
  subgraph prelude [Optional prelude]
    TSPEC[to-spec]
    G[grillme]
    U[understand]
    H[system-hld]
    SL[slice]
  end
  subgraph core [Core loop]
    D[design]
    T[tdd]
    TS[tasksplit]
    I[implement]
  end
  subgraph optional [Optional]
    R[review or third-party]
  end
  TSPEC --> G
  TSPEC --> H
  G --> D
  U --> D
  H --> SL --> D
  SL --> D
  D --> T --> TS --> I
  I -.-> R
```

## Which prelude skills to run

| Situation | Run |
|-----------|-----|
| Requirements doc / PRD draft already exists | `/to-spec <path>` → then `/grillme` if still thin |
| Spec empty or vague (no source doc) | `/grillme` |
| Existing codebase | `/understand` (attach `@artifacts/SPEC.md`) |
| New product or major system shape | `/to-spec` or `/grillme` → `/system-hld` → `/slice` |
| Large multi-feature change | `/slice` after `/understand` (`<FEATURE>_PLAN.contract.yaml`) or `/system-hld` (`SYSTEM_HLD.contract.yaml`) |
| Brownfield architecture friction | `/improve-code-architecture`, then `/grillme` for the chosen scope |
| Small focused change in known repo | `/understand` → `/design <FEATURE>` |

## Core commands

| Command | Purpose |
|---------|---------|
| `/design` | Ask what to design; derive feature ID |
| `/design <FEATURE>` | Feature design — classifies db/api/tasks; conditional DB/API artifacts |
| `/design <FEATURE> approved` | Approve the complete presented design when no blocking questions remain |
| `/tdd <FEATURE>` | Test cases `TC-*` after `design_status: approved` |
| `/tasksplit <FEATURE>` | Task queue `FEATURE:Cn` |
| `/implement` | Next pending task (one approved queue) |
| `/implement <FEATURE>` | Next task for that feature, or lite if no queue |
| `/implement <TASK_ID>` | That task only |

## Approval gates

1. **Design** — One coherent design review; explicit whole-design `design_status: approved` before `/tdd`. Do not approve while `design.compatibility.blocking` is true. Investigation is batched; stop only for material human decisions or final approval.
2. **Tasks** — `tasks_status: approved` on `<FEATURE>_TASKS.contract.yaml` before queued `/implement`. Queued and lite `/implement` also stop when `<FEATURE>.contract.yaml` has `design.compatibility.blocking: true`.
3. **Code quality** — human-owned (tests, PR, `/review`, or a third-party review skill). **Not** a queue gate.

## Per-feature loop

```text
/design AUTH
# approved
/tdd AUTH
/tasksplit AUTH
# tasks approved
/implement
# optional: /review AUTH:C1  or  Ponytail / other review skill
/implement
```

## Routes

| Route | Typical sequence |
|-------|------------------|
| Lite | `/design` → `/implement <FEATURE>` when `needs_tasks: false`. `/slice` first only when the change is a catalog, not one feature. |
| Standard | Prelude as needed → `/design` → `/tdd` → `/tasksplit` → `/implement` until the queue is empty |
| Compliance-heavy | Standard, plus `/implement <TASK_ID>` per chunk and optional `/learn` |

When `/design` sets `delivery.needs_tasks: false`, skip the queue and use `/implement <FEATURE>`, or keep a single `FEATURE:C1` from `/tasksplit`.

## Artifacts

The folder is the resolved context directory (`artifacts/` by default). Contracts use `workflow_profile: devflow`. The contract is the handoff; Markdown is an optional design review or other derived view, not a second source of truth. Emit `_DB*`, `_API*`, `_TDD*`, and `_TASKS*` only when they apply.

| Human doc | Machine contract |
|-----------|------------------|
| `artifacts/SPEC.md` | — |
| *(optional plan review)* `<FEATURE>_PLAN.md` | `<FEATURE>_PLAN.contract.yaml` |
| `artifacts/SYSTEM_HLD.md` | `artifacts/SYSTEM_HLD.contract.yaml` |
| `artifacts/FEATURE_SLICES.md` | `artifacts/FEATURE_SLICES.contract.yaml` |
| *(optional design review)* `<FEATURE>_DESIGN.md` | `<FEATURE>.contract.yaml` |
| *(optional DB review)* `<FEATURE>_DB.md` | `<FEATURE>_DB.contract.yaml` when `needs_db` |
| *(optional API review)* `<FEATURE>_API.md` | `<FEATURE>_API.contract.yaml` when `needs_api` |
| *(optional test plan)* `<FEATURE>_TDD.md` | `<FEATURE>_TDD.contract.yaml` |
| *(optional task summary)* `<FEATURE>_TASKS.md` | `<FEATURE>_TASKS.contract.yaml` |
| `<FEATURE>_C<n>_REVIEW.md` *(optional `/review`)* | `<FEATURE>_C<n>_REVIEW.contract.yaml` |
| `artifacts/SECURITY_REVIEW.md` *(optional)* | `artifacts/SECURITY_REVIEW.contract.yaml` |
| `artifacts/LEARNINGS.md` (append-only) | `<FEATURE>_C<n>_LEARN.contract.yaml` |

`/review` reports in chat by default and writes the review pair only when asked. `/security-review` and `/learn` are optional.

## Advanced (optional)

- `/review` — optional Devflow checklist
- `/security-review` — optional uncommitted-change security scan (linters / SAST + semantic)
- `/learn` — optional

Existing-repo principles: [DELTA_PRINCIPLES.md](DELTA_PRINCIPLES.md). Old names (`/plan-feature`, `/feature-*`) → **`/design`**.
