---
name: tasksplit
description: >-
  Derive TC-* cases from an approved design, then the FEATURE:Cn queue.
  The YAML contracts are the durable output. Invoke /tasksplit FEATURE
  before queued /implement. One human approval covers cases and the queue.
---

# /tasksplit <FEATURE> — Cases and task queue

Outcome: `{context_dir}/<FEATURE>_TDD.contract.yaml` maps acceptance criteria to `TC-*` cases, and `{context_dir}/<FEATURE>_TASKS.contract.yaml` is a draft queue when a queue is warranted. The chat shows both. The human approves the queue once.

## Inputs

- **Required:** `{context_dir}/<FEATURE>.contract.yaml` with `design_status: approved`.
- **Read:** `acceptance_criteria`, `delivery.needs_db`, `delivery.needs_api`, and `delivery.needs_tasks`.
- **Optional:** `{context_dir}/<FEATURE>_DB.contract.yaml` and `{context_dir}/<FEATURE>_API.contract.yaml` when those delivery flags are true.
- **Optional:** `{context_dir}/FEATURE_SLICES.contract.yaml` for slice `in_scope` and `out_of_scope`.
- **Optional:** an existing `{context_dir}/<FEATURE>_TDD.contract.yaml` when refreshing cases.
- Do not invoke before design approval.

## Outputs

The case step and the queue are one pass. Do not implement product code or tests, and do not edit application source.

| Path | When |
|------|------|
| `{context_dir}/<FEATURE>_TDD.contract.yaml` | Acceptance criteria exist |
| `{context_dir}/<FEATURE>_TASKS.contract.yaml` | A queue is warranted |
| `{context_dir}/<FEATURE>_TDD.md` | Only when the human asks, or the matrix needs a separate review |
| `{context_dir}/<FEATURE>_TASKS.md` | Only when the human asks |

Markdown is a projection of the contract. Do not keep a second definition of cases or tasks.

### Test-case contract

```yaml
contract_version: "1"
artifact: feature_tdd
workflow_profile: devflow
feature_id: "<FEATURE>"
feature_contract_path: "{context_dir}/<FEATURE>.contract.yaml"
feature_db_contract_path: "{context_dir}/<FEATURE>_DB.contract.yaml"
feature_api_contract_path: "{context_dir}/<FEATURE>_API.contract.yaml"
summary: "<one sentence>"
cases:
  - id: TC-001
    summary: "<what is checked>"
    traces_to: []
    kind: happy
order: []
open_questions: []
assumptions: []
```

`kind` is `happy`, `edge`, or `failure`. Every case traces to an `AC-*` id or a named assumption. Cover the happy path, the edges, and the failures the acceptance criteria imply.

### Task contract

```yaml
contract_version: "1"
artifact: feature_tasks
workflow_profile: devflow
feature_id: "<FEATURE>"
tasks_status: draft
current_task: null
feature_contract_path: "{context_dir}/<FEATURE>.contract.yaml"
tdd_contract_path: "{context_dir}/<FEATURE>_TDD.contract.yaml"
summary: "<one sentence>"
tasks:
  - id: FEATURE:C1
    status: pending
    summary: "<one line>"
    depends_on: []
    scope_in: []
    scope_out: []
    implements_cases: []
ordered_sequence: []
open_questions: []
assumptions: []
```

Task `status` is `pending`, `in_progress`, or `done`. `tasks_status` is `draft` or `approved`. `implements_cases` lists `TC-*` ids when cases exist. Each task has `id`, `summary`, `depends_on`, `scope_in`, and `scope_out`. Dependencies are acyclic. Write `tasks_status: draft` and `current_task: null`.

## Gates

- Missing feature contract → stop and suggest `/design <FEATURE>`.
- `design_status` is not `approved` → stop. Do not invoke before design approval.
- No acceptance criteria → stop and ask for a design refresh. Do not invent requirements.
- A delivery flag is true and the matching DB or API contract is missing → name that gap before continuing. Do not invent the missing contract.
- No safe chunking basis → record an open question and ask. Do not emit an empty queue.
- Invalid dependency or overlapping scope → fix that before asking for approval.
- `tasks_status` stays `draft` and every task stays `pending` until the human approves. No source edits, no `in_progress` or `done`, and no `/implement` while the queue is draft.

## Done when

- Case ids, `traces_to`, task ids, and acyclic `depends_on` pass `devflow-ai validate`. Both files, when required, exist before you finish.
- When `delivery.needs_tasks` is false, the next command is lite `/implement <FEATURE>`. Do not run it. Write a single `FEATURE:C1` only when traceability needs it. Otherwise skip the queue file.
- Stop for explicit human approval. Show the queue with `tasks_status: draft`. Set `tasks_status: approved` only after that approval, then stop.

## Stop and ask when

- Design approval is missing.
- Acceptance criteria are missing.
- Two tasks would edit the same files and the split is not obvious.

## Next

After approval, `/implement`. When no queue was written, `/implement <FEATURE>`.

The deprecated `/tdd` alias runs only the case step above and does not write the queue.

## Guidance

Re-run when scope or acceptance criteria change. A material change after approval resets `tasks_status` to draft.
