# Dev Loop

Canonical workflow for **devflow**. One loop for all projects — optional prelude skills depend on **repo state**, not a workflow category.

Doc index: [README.md](README.md). Install: [GETTING_STARTED.md](GETTING_STARTED.md).

## Overview

```text
Optional prelude (pick what you need):
  /to-spec | /grillme spec | /understand | /improve-code-architecture | /system-hld | /slice

Small change:
  /change

Core loop (per feature):
  /design <FEATURE> → /tasksplit → /implement
```

```mermaid
flowchart TB
  subgraph prelude [Optional prelude]
    TSPEC[to-spec]
    G[grillme spec]
    U[understand]
    H[system-hld]
    SL[slice]
  end
  subgraph fast [Small change]
    CH[change]
  end
  subgraph core [Core loop]
    D[design]
    TS[tasksplit]
    I[implement]
  end
  subgraph optional [Optional]
    R[review or third-party]
  end
  TSPEC --> G
  TSPEC --> H
  G --> D
  U --> SL
  U --> D
  H --> SL --> D
  D --> TS --> I
  CH --> I
  I -.-> R
```

`/change` investigates, stops for one approval, then implements in that same skill. It does not call `/implement`.

## Which prelude skills to run

| Situation | Run |
|-----------|-----|
| Requirements doc / PRD draft already exists | `/to-spec <path>` → then `/grillme spec` if still thin |
| Spec empty or vague (no source doc) | `/grillme spec` |
| New product or major system shape | `/to-spec` or `/grillme spec` → `/system-hld` → `/slice` |
| Large multi-feature change | `/slice` after `/understand` (`<FEATURE>_PLAN.contract.yaml`) or `/system-hld` (`SYSTEM_HLD.contract.yaml`) |
| Brownfield architecture friction | `/improve-code-architecture`, then the owning skill for the chosen scope |
| Change will be sliced, or the investigation needs more than about 12 files | `/understand` → `/design` or `/slice` |
| Bug fix or one-task feature | `/change` |

`/grillme hld` and `/grillme lld` only propose in chat. `/system-hld` writes `SYSTEM_HLD.*`. `/design` writes `<FEATURE>.contract.yaml`.

## Core commands

| Command | Purpose |
|---------|---------|
| `/design` | Ask what to design; derive feature ID |
| `/design <FEATURE>` | Feature design — classifies db/api/tasks; conditional DB/API artifacts |
| `/design <FEATURE> approved` | Approve the complete presented design when no blocking questions remain |
| `/tasksplit <FEATURE>` | `TC-*` cases, then the `FEATURE:Cn` queue, one approval |
| `/implement` | Next pending task (one approved queue); append a lesson when one is durable |
| `/implement <FEATURE>` | Next task for that feature, or lite if no queue |
| `/implement <TASK_ID>` | That task only |
| `/change` | Small change: one chat plan, one approval, then implement and check |

## Approval gates

1. **Design** — One coherent design review. Explicit whole-design `design_status: approved` before `/tasksplit`. Do not approve while `design.compatibility.blocking` is true. A small brownfield change does not need an approved `/understand` plan unless it will be sliced or the read-only pass needs more than about 12 files.
2. **Small change** — `/change` has the same rule: `design_status: approved` only after the human approves the chat plan. The proposal is not approval.
3. **Tasks** — `tasks_status: approved` on `<FEATURE>_TASKS.contract.yaml` before queued `/implement`. `/tasksplit` writes the cases and the queue in one pass, so this approval covers both. Queued and lite `/implement` also stop when `design.compatibility.blocking` is true.
4. **Code quality** — human-owned (tests, PR, `/review`, or a third-party review skill). **Not** a queue gate.

## Per-feature loop

```text
/design AUTH
# approved
/tasksplit AUTH
# cases and tasks approved together
/implement
# optional lesson append; optional /review AUTH:C1
/implement
```

## Routes

| Route | Typical sequence |
|-------|------------------|
| Small change | `/change`. One approval. Escalate to `/design` for a migration, a public API change, a blocking compatibility risk, or more than one task. |
| Lite | `/design` → `/implement <FEATURE>` when `needs_tasks: false`. `/tasksplit` still writes cases; it writes a queue only when one is useful. |
| Standard | Prelude as needed → `/design` → `/tasksplit` → `/implement` until the queue is empty |
| Compliance-heavy | Standard, plus `/implement <TASK_ID>` per chunk. Lessons append when they are durable. |

## Artifacts

The folder is the resolved context directory (`artifacts/` by default). Contracts use `workflow_profile: devflow`. The contract is the handoff. Markdown is an optional derived view, not a second source of truth. Emit `_DB*`, `_API*`, `_TDD*`, and `_TASKS*` only when they apply.

| Human doc | Machine contract | Owner |
|-----------|------------------|--------|
| `artifacts/SPEC.md` | — | `/to-spec` synthesizes; `/grillme spec` refines |
| *(optional plan review)* `<FEATURE>_PLAN.md` | `<FEATURE>_PLAN.contract.yaml` | `/understand` |
| `artifacts/SYSTEM_HLD.md` | `artifacts/SYSTEM_HLD.contract.yaml` | `/system-hld` |
| `artifacts/FEATURE_SLICES.md` | `artifacts/FEATURE_SLICES.contract.yaml` | `/slice` |
| *(optional design review)* `<FEATURE>_DESIGN.md` | `<FEATURE>.contract.yaml` | `/design`, or `/change` for a lite contract |
| *(optional DB review)* `<FEATURE>_DB.md` | `<FEATURE>_DB.contract.yaml` when `needs_db` | `/design` |
| *(optional API review)* `<FEATURE>_API.md` | `<FEATURE>_API.contract.yaml` when `needs_api` | `/design` |
| *(optional test plan)* `<FEATURE>_TDD.md` | `<FEATURE>_TDD.contract.yaml` | `/tasksplit` |
| *(optional task summary)* `<FEATURE>_TASKS.md` | `<FEATURE>_TASKS.contract.yaml` | `/tasksplit` creates it; `/implement` updates task status |
| `<FEATURE>_C<n>_REVIEW.md` *(optional `/review`)* | `<FEATURE>_C<n>_REVIEW.contract.yaml` | `/review` |
| `artifacts/SECURITY_REVIEW.md` *(optional)* | `artifacts/SECURITY_REVIEW.contract.yaml` | `/security-review` |
| `artifacts/LEARNINGS.md` (append-only) | — | `/implement` appends; `/learn` is a deprecated alias |

`/design` and `/implement` read `LEARNINGS.md` when it exists. `/review` reports in chat by default and writes the review pair only when asked. `/security-review` is optional.

There is no per-task LEARN contract. `/review` reads `current_task` from the tasks contract, not from the understand plan.

## Deprecated for one release

| Command | What it does now |
|---------|------------------|
| `/tdd <FEATURE>` | Case step only. Does not write the queue. Prefer `/tasksplit`. |
| `/learn <TASK_ID>` | Appends `LEARNINGS.md` only. Prefer letting `/implement` append when a lesson is durable. |

## Advanced (optional)

- `/review` — optional Devflow checklist
- `/security-review` — optional uncommitted-change security scan (linters / SAST + semantic)

Existing-repo principles: [DELTA_PRINCIPLES.md](DELTA_PRINCIPLES.md). Old names (`/plan-feature`, `/feature-*`) → **`/design`**.
