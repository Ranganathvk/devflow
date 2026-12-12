---
name: understand
description: >-
  Bounded brownfield investigation before design. Writes one feature-plan
  contract and asks only what the repo cannot answer. Invoke /understand,
  /understand FEATURE, or /understand "description".
---

# /understand [<FEATURE> | "description"]

Outcome: `{context_dir}/<FEATURE>_PLAN.contract.yaml` is a draft plan, or ready for `/design` after the human approves it. Never chain `/design`, `/tasksplit`, `/implement`, or `/change` in this invocation.

## When to skip

Use `/change` for a bug fix or a feature that fits one task. Use `/design` directly when the read-only pass stays within about 12 files and the change is not heading to `/slice`. Use this skill when the change will be sliced or the investigation needs more than about 12 files.

## Inputs

- **Required:** the consumer repository, read-only, when it is available.
- **Optional:** `{context_dir}/SPEC.md` and `{context_dir}/PROJECT_STATE.md`.
- **Resume:** read `{context_dir}/<FEATURE>_PLAN.contract.yaml` first when it exists.
- The 12-file bound in AGENTS.md applies.
- Propose a feature id matching `^[A-Z][A-Z0-9_]{1,31}$` when the message does not name one.
- Do not require or look for `UNDERSTAND.contract.yaml`.

## Outputs

Write one file: `{context_dir}/<FEATURE>_PLAN.contract.yaml`, using the feature id exactly as given. It is the resume state and the contract `/design` reads (`approval.status`, `ready_for_design`).

Do not create `UNDERSTAND.contract.yaml`. Do not create a second plan or any other contract. Do not create `<FEATURE>_PLAN.md` unless the human asks or a separate review document materially helps. Derive any Markdown from the contract.

### Contract shape

```yaml
contract_version: "1"
artifact: feature_plan
workflow_profile: devflow
feature_id: "<FEATURE>"
title: "<short title>"
understand_status: draft # draft | ready
updated_at: "YYYY-MM-DD"
ready_for_design: false
intent:
  problem_statement: "<human-confirmed or SPEC-grounded>"
  business_goal: "<human-confirmed or SPEC-grounded>"
summary: "<concise current understanding>"
scope:
  in_scope: []
  out_of_scope: []
domains: []
components: []
evidence_paths: [] # path, role: entry|service|repository|config|test|migration|other, claim
patterns: [] # id, summary, evidence_paths
dependencies: []
constraints: [] # id, category: compat|security|performance|deploy|migration|other, summary, blocking
risks: []
open_questions: [] # id, question, blocking, why_blocking
assumptions: []
searches: [] # query, result, evidence_paths
approval:
  status: pending # pending | approved
  approved_at: null
  notes: ""
downstream_skills:
  - design
```

## Gates

- `/understand` with no intent in the message or SPEC → ask what to investigate.
- `/understand "add OTP login"` → propose the feature id, then investigate that intent.
- Brownfield only. Empty-spec greenfield goes to `/grillme` or `/to-spec`.
- Write the plan and stop. Leave `ready_for_design: false`, `understand_status: draft`, and `approval.status` `pending` until an explicit human approval. The checklist is not approval.
- A requirement change on an approved plan sets `approval.status` back to `pending` and says which facts changed.

## Done when

The plan file is already written in that draft state. Do not set `approved` or `ready` in that write.

Ask for approval only when all of these hold:

- The problem and the business goal are human-confirmed or taken from SPEC.
- Domain and responsible components cite evidence paths.
- In-scope and out-of-scope boundaries are explicit.
- Each material in-scope component has an evidence path, or a blocking unknown.
- One analogous pattern is cited, or a search records none found and includes the query.
- Material dependencies, constraints, and risks are captured, or their absence is explicit.
- No blocking open question remains.

The chat covers intent, scope, evidence, patterns, constraints, risks, and non-blocking unknowns, then asks for approval.

## Stop and ask when

- Intent is missing or vague. Ask one question. Do not invent behavior.
- The repo is unavailable. Persist known intent, give one search request, and stop.
- A search is empty. Record the query and the result, and try another entry path before concluding none found.
- Evidence conflicts and the conflict changes the next safe step.
- The next step needs product intent, a business rule, or a scope decision. Persist, ask, and stop. Resume with `/understand <FEATURE>`.

## Next

`/design <FEATURE>` after the human approves the plan.

## Guidance

Put the file you opened next to each component claim. One analogous pattern is enough, or one recorded search that found none and includes the query. Leave the design approach for `/design`.
