---
name: design
description: >-
  Design one feature into a contract and stop for whole-design approval.
  Invoke /design FEATURE, /design "description", or /design FEATURE approved.
---

# /design [<FEATURE> | "description"] [approved]

Outcome: `{context_dir}/<FEATURE>.contract.yaml` is a coherent draft, or `design_status: approved` after the human approves this design.

## Inputs

- **Required:** `{context_dir}/SPEC.md`.
- **Read when present:** `{context_dir}/LEARNINGS.md`, so earlier lessons change this design.
- **Plan, required only when the change will be sliced or the read-only pass needs more than about 12 source, config, or test files:** `{context_dir}/<FEATURE>_PLAN.contract.yaml` with `ready_for_design: true` and `approval.status` `approved`. If that plan is missing or unapproved, stop and suggest `/understand <FEATURE>`.
- **Small brownfield:** no approved plan is required. Investigate read-only inside the 12-file bound and record `design.evidence_paths` on the feature contract.
- **Optional:** `{context_dir}/FEATURE_SLICES.contract.yaml` and `{context_dir}/SYSTEM_HLD.contract.yaml`.
- **Required for impact:** the consumer repo, read-only.

## Outputs

| Path | When |
|------|------|
| `{context_dir}/<FEATURE>.contract.yaml` | Always. Canonical feature state and approval. |
| `{context_dir}/<FEATURE>_DESIGN.md` | Optional when separate human review adds value or is requested. Derive it from the contract. |
| `{context_dir}/<FEATURE>_DB.contract.yaml` | Only when `delivery.needs_db` is true |
| `{context_dir}/<FEATURE>_API.contract.yaml` | Only when `delivery.needs_api` is true |
| `{context_dir}/<FEATURE>_DB.md` | Optional readable view when a separate data review helps or is requested |
| `{context_dir}/<FEATURE>_API.md` | Optional readable view when a separate interface review helps or is requested |

The feature contract is the handoff. Markdown is derived from it. Do not rename `feature_id`. Criterion ids match `^AC-[0-9]+$`; the sentence is `given_when_then`.

### Feature contract

```yaml
# Quote values that contain a colon. Multi-line text uses |.
contract_version: "1"
artifact: feature
workflow_profile: devflow
feature_id: "<FEATURE>"
title: "<short title>"
design_status: draft # draft | approved
approved_at: null
spec_path: "{context_dir}/SPEC.md"
feature_plan_contract_path: null
feature_slices_contract_path: null
summary: "<problem and intended outcome>"
in_scope: []
out_of_scope: []
acceptance_criteria:
  # - id: AC-001
  #   given_when_then: "Given ... When ... Then ..."
design:
  approach: "<chosen approach and rationale>"
  components: []
  evidence_paths: []
  alternatives: []
  failure_modes: []
  observability: []
  security: []
  compatibility:
    blocking: false # true while an unresolved compatibility risk blocks approval and /implement
    notes: []
  migration_and_deployment: []
delivery:
  needs_db: false
  needs_api: false
  needs_tasks: false
  notes: "<rationale for classification>"
depends_on: []
open_questions: []
risks: []
assumptions: []
```

### DB contract

Write `{context_dir}/<FEATURE>_DB.contract.yaml` only when `delivery.needs_db` is true.

```yaml
contract_version: "1"
artifact: feature_db
feature_id: "<FEATURE>"
feature_contract_path: "{context_dir}/<FEATURE>.contract.yaml"
summary: "<one sentence>"
persistence:
  primary_store: sql # sql | document | kv | file | none | TBD
entities: []
relationships: []
migrations: []
consistency_and_transactions: []
backfill_and_rollback: []
open_questions: []
```

### API contract

Write `{context_dir}/<FEATURE>_API.contract.yaml` only when `delivery.needs_api` is true.

```yaml
contract_version: "1"
artifact: feature_api
feature_id: "<FEATURE>"
feature_contract_path: "{context_dir}/<FEATURE>.contract.yaml"
summary: "<one sentence>"
style:
  protocol: rest # rest | grpc | graphql | cli | in_process | event | TBD
operations: []
auth_and_authorization: []
validation_and_errors: []
compatibility: []
observability: []
open_questions: []
```

## Gates

- `/design` with no clear intent → ask what to design.
- `/design "add OTP login"` → propose a feature id matching `^[A-Z][A-Z0-9_]{1,31}$` and begin.
- `/design <FEATURE>` → create or resume the draft at `{context_dir}/<FEATURE>.contract.yaml`. Do not rename the id, overwrite approved decisions, or silently reset status.
- One unresolved material decision → record it in `open_questions`, keep `design_status: draft`, ask one question, and stop. Resume with `/design <FEATURE>`.
- `/design <FEATURE> approved` approves the whole draft only when the human sent that approval, no blocking question remains, and `design.compatibility.blocking` is not true. Do not add `approved` yourself.
- Any material scope or design change after approval resets `design_status` to draft and requires approval again.
- Set `design_status: approved` only after explicit human approval. "Not yet" keeps `draft`. Do not edit application source. `/tasksplit` must refuse otherwise. The deprecated `/tdd` alias refuses too.
- When the change affects an existing shape or behaviour, write `design.compatibility` (`blocking` and `notes`). Do not omit it. `blocking: true` keeps `design_status: draft` until the human resolves or re-scopes it. An unresolved security or migration risk does the same.
- Missing acceptance criteria → one question. Do not send the work to `/tasksplit` yet.

## Delivery

Infer the flags from confirmed intent, SPEC, brownfield evidence, and system context. Record the rationale in `delivery.notes`. Ask one question when uncertainty would change the design, and keep the rest as draft. A true `needs_db` or `needs_api` requires the matching `_DB` or `_API` contract in this invocation; otherwise leave the flag false.

| Flag | True when |
|------|-----------|
| `needs_db` | Persistence, entities, schema, or migrations change |
| `needs_api` | An HTTP, RPC, event, CLI, or external integration changes |
| `needs_tasks` | The change is safer behind an approved task queue than as one lite implement |

Lite versus a queue is `delivery.needs_tasks`. A bug fix or one-task feature can use `/change` instead of this skill.

## Done when

- The draft states behavior, scope, acceptance criteria, the three delivery flags, the chosen approach, and the risks that apply (failure, security, compatibility, migration).
- DB and API contracts exist only for flags that are true (`devflow-ai validate`) and are written before you finish.
- When nothing blocking remains, ask for whole-design approval. Leave `design_status: draft` until the human gives it.

## Stop and ask when

- SPEC is missing. Suggest `/grillme` or `core/templates/SPEC.template.md`. Do not fabricate product intent.
- The repo is unavailable. Label the assumptions, ask for one piece of evidence, and stay in draft.
- Evidence conflicts and the conflict would change a material decision.

## Next

After approval, `/tasksplit <FEATURE>`. `/implement` is a later invocation: lite when `delivery.needs_tasks` is false, otherwise after the queue is approved.

## Guidance

Cite paths you opened in `design.evidence_paths`. Do not edit application source.
