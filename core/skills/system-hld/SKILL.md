---
name: system-hld
description: >-
  Write a compact system HLD and SYSTEM_HLD.contract.yaml from SPEC.
  Invoke /system-hld when system shape is needed before /slice.
  Does not replace /design.
---

# /system-hld

Outcome: `{context_dir}/SYSTEM_HLD.contract.yaml` lets `/slice` list containers and constraints, with a short `{context_dir}/SYSTEM_HLD.md` beside it.

## Inputs

- **Required:** `{context_dir}/SPEC.md` in full.
- **Optional:** `{context_dir}/PROJECT_STATE.md`.
- Do not edit `{context_dir}/SPEC.md`. Do not invent scope the SPEC or the human has not confirmed.

## Outputs

| Path | Change |
|------|--------|
| `{context_dir}/SYSTEM_HLD.md` | Created or replaced |
| `{context_dir}/SYSTEM_HLD.contract.yaml` | Created or replaced |

No other files. Replace by default. Merge existing HLD text only when the human asks to keep named sections.

This skill is the only writer of these two files. `/grillme hld` proposes in chat and does not write them. Ask one question at a time when SPEC cannot bound the structure.

`SYSTEM_HLD.md` includes a system-context diagram (actors and the boundary), a logical-containers table, open questions, and a traceability table. Prefer ≤ ~200 lines. Reuse SPEC ids when they exist; otherwise assign `SYS-REQ-001` and onward in that table only.

### Contract shape

```yaml
contract_version: "1"
artifact: system_hld
workflow_profile: devflow
spec_path: {context_dir}/SPEC.md
summary: "<one paragraph, SPEC-grounded>"
product_boundary:
  in_scope: []
  out_of_scope: []
actors: []
  # - id: human_developer
  #   description: "..."
logical_containers: []
  # - id: core
  #   name: Framework core
  #   responsibility: "..."
  #   technology: null
artifact_conventions: []
downstream_skills: []
  # slice, design — strings only
integrations: []
  # - id, consumer, provider, protocol, auth, notes
constraints: []
open_questions: []
assumptions: []
  # id, statement, risk_if_wrong, confirm_via
```

Unknown scalars are `null`. Unknown lists are empty. Each gap has an `open_questions` entry. Do not fabricate values.

## Gates

- SPEC missing → stop. Point at `core/templates/SPEC.template.md`. Do not draft an HLD from guesswork.
- SPEC too thin to bound structure → ask one question at a time until it can. When intent itself is missing, stop and recommend `/grillme spec`.
- Do not use this skill for one feature's deep design. That is `/design <FEATURE>`.
- Do not run on an empty or purely aspirational SPEC.

## Done when

- `logical_containers` and `constraints` are enough for `/slice` without opening the markdown.
- Major SPEC structure (goals, boundary, layout, workflow, artifacts) appears in the contract, the markdown, or both.
- Unknowns are `null` or empty lists plus `open_questions`.
- The chat lists numbered gaps, whether `SYS-REQ-*` ids were assigned, and the next command.

## Stop and ask when

- One answer would change the product boundary or the container split.
- A SPEC heading implies structure the contract cannot represent yet.

## Next

`/slice` when the contract is in place. `/grillme spec` when intent is still thin.

## Guidance

Leave technology `null` unless SPEC names it. Traceability rows name a SPEC heading. Keep the prose short; the contract holds the structure. Contract keys stay stable: extend them, do not rename them.
