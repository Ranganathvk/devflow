---
name: change
description: >-
  Small-change lane. Investigate, propose a plan in chat, and after one
  explicit human approval write a lite feature contract, implement, and
  verify. Invoke /change for a bug fix or a feature that fits one task.
  Escalate to /design when the change grows.
---

# /change [<FEATURE> | "description"]

Outcome: one small change is implemented after the human approves a lite `{context_dir}/<FEATURE>.contract.yaml`. This skill never approves its own proposal.

## Inputs

- **Required:** `{context_dir}/SPEC.md`.
- **Read when present:** `{context_dir}/LEARNINGS.md`.
- **Optional:** an existing `{context_dir}/<FEATURE>.contract.yaml` to resume. Do not overwrite an approved design that has grown past this lane.
- **Checks:** the `checks` list in repo-root `devflow.context.yaml`, run in order.
- The repo, read-only, until the human approves. Stay inside the 12-file bound.

## Outputs

| Path | When |
|------|------|
| `{context_dir}/<FEATURE>.contract.yaml` | After the human approves the chat proposal |
| Source and tests | The approved file list only |
| `{context_dir}/LEARNINGS.md` | Append only, when a durable lesson came up |

Do not write `{context_dir}/<FEATURE>_DB.contract.yaml` or `{context_dir}/<FEATURE>_API.contract.yaml`.
Do not write `{context_dir}/<FEATURE>_TASKS.contract.yaml` or `{context_dir}/<FEATURE>_TDD.contract.yaml`.
Do not write `{context_dir}/<FEATURE>_PLAN.contract.yaml`.

The lite contract uses the same keys as `/design`. Criterion ids match `^AC-[0-9]+$`; the sentence is `given_when_then`. `delivery.needs_tasks`, `delivery.needs_db`, and `delivery.needs_api` stay false on this lane.

```yaml
contract_version: "1"
artifact: feature
workflow_profile: devflow
feature_id: "<FEATURE>"
title: "<short title>"
design_status: draft
approved_at: null
spec_path: "{context_dir}/SPEC.md"
feature_plan_contract_path: null
feature_slices_contract_path: null
summary: "<problem and intended outcome>"
in_scope: []
out_of_scope: []
acceptance_criteria: []
  # - id: AC-001
  #   given_when_then: "Given ... When ... Then ..."
design:
  approach: "<chosen approach>"
  components: []
  evidence_paths: []
  alternatives: []
  failure_modes: []
  observability: []
  security: []
  compatibility:
    blocking: false
    notes: []
  migration_and_deployment: []
delivery:
  needs_db: false
  needs_api: false
  needs_tasks: false
  notes: "<why this stayed on /change>"
depends_on: []
open_questions: []
risks: []
assumptions: []
```

## Gates

- No clear intent → ask what to change. Propose a feature id matching `^[A-Z][A-Z0-9_]{1,31}$` when the message does not name one.
- First response is a chat plan: scope, acceptance criteria, files, and checks. Do not write the contract in that turn, and do not edit source. Wait until the human approves that plan.
- Set `design_status: approved` only after explicit human approval of that proposal. The proposal itself is not approval. Silence is not approval. "Not yet" keeps `design_status: draft`.
- Escalate, write nothing, and do not implement when the change needs a database migration, changes a public API, `design.compatibility.blocking` would be true, or the work is more than one task. Setting `delivery.needs_db` or `delivery.needs_api` true is that escalation, not a lite contract.
- One change per invocation. Apply the same scope lock as `/implement`. Do not start `/implement` or `/design` yourself.

## Done when

- The approved lite contract is written and matches the chat plan. No source edit happened before that approval.
- The edit stays inside the approved file list.
- Configured checks passed, or the human waived checks in this conversation because none are configured.
- The chat names the paths, the checks, and `/review` as optional.
- A durable lesson, when there was one, was appended to `{context_dir}/LEARNINGS.md` with 1–3 bullets under `## <YYYY-MM-DD> — <FEATURE>`. Append only.

## Stop and ask when

- Intent, acceptance criteria, or the file list is still ambiguous.
- The 12-file bound is not enough. Suggest `/understand` when the change will be sliced, otherwise `/design`.
- An escalation condition above is true. Suggest `/design <FEATURE>`.

## Next

`/review` is optional. On escalation, `/design <FEATURE>`.

## Guidance

The first reply is the chat plan only. It writes no files and does not edit source.
