---
name: improve-code-architecture
description: >-
  Scan a brownfield codebase for deepening opportunities, post the report in chat,
  then grill the candidate the human picks. Does not implement code.
disable-model-invocation: true
---

# /improve-code-architecture [<path or subsystem>]

Outcome: a chat-only shortlist of deepening candidates and, after the human picks, a handoff to SPEC, HLD, or feature design. No application source is edited.

## When to invoke

- `/improve-code-architecture` — brownfield friction, shallow modules, or hard-to-test areas.
- `/improve-code-architecture <path or subsystem>` — scope to that area and skip hot-spot inference.
- Optional after `/understand`, or before a large `/design`.
- Do not invoke when the repo has no application code.

## Inputs

- **Required:** `{context_dir}/SPEC.md` (domain vocabulary and product boundary).
- **Optional:** `{context_dir}/PROJECT_STATE.md`; ADRs under `docs/` that touch the scoped area.
- Consumer repo, read-only. Use the human's path when they named one; otherwise `git log --oneline -40` and prefer paths that keep changing.

## Outputs

| Phase | Where |
|-------|--------|
| Candidate report | Chat only |
| Product boundary or a new domain term, after the human picks | `{context_dir}/SPEC.md`, product-level only |
| A rejection the human wants kept | `{context_dir}/PROJECT_STATE.md` or `docs/adr/` |

Do not write `SYSTEM_HLD.contract.yaml` or `<FEATURE>.contract.yaml` from this skill. Do not write the report into the repo. Do not edit SPEC to hold stack, API, or module detail; that conflict belongs in the HLD or feature design handoff.

## Gates

- No application code → stop.
- SPEC missing → stop and suggest `/grillme spec` or `/to-spec`.
- Do not propose interface signatures before the human picks a candidate.
- Do not mark any artifact approved.

## Done when

- Three to five candidates, each with files, the problem, the deepening, the wins, and a strength: `Strong`, `Worth exploring`, or `Speculative`.
- Titles use SPEC domain words.
- One recommended candidate and one pick question.
- After the pick, one question per turn until the handoff scope is clear.

## Stop and ask when

- A candidate contradicts an ADR and the friction is real. Surface that conflict; do not re-litigate every ADR.
- The human rejects a candidate for a load-bearing reason. Offer to record it. Skip an ephemeral "not now".

## Next

| Scope of the pick | Command |
|-------------------|---------|
| Product boundary or domain term | `/grillme spec` |
| System-wide seam or container shape | `/grillme hld` |
| One feature or bounded subsystem | `/grillme lld <FEATURE>` |
| The deepening implies new feature boundaries | `/slice` |
| Design for that feature is already approved | `/tasksplit` then `/implement` |

## Guidance

Name modules, interfaces, implementations, depth, seams, adapters, leverage, and locality — not component, service, API, or boundary. Prefer a deepening that concentrates complexity and makes the interface the test surface. A short list of module hops is enough for before/after; add a diagram only when the list is unclear.
