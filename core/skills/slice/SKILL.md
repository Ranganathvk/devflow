---
name: slice
description: >-
  Vertical feature catalog (FEATURE_SLICES.md + contract) from a system HLD
  or an /understand plan. Next: /design FEATURE.
---

# /slice

Outcome: `{context_dir}/FEATURE_SLICES.contract.yaml` names vertical features a later `/design` can start from, with an acyclic dependency order.

## Inputs

- **Required:** `{context_dir}/SPEC.md`.
- **HLD-driven** (after `/system-hld`): read `{context_dir}/SYSTEM_HLD.contract.yaml` — `summary`, `product_boundary`, `logical_containers`, `constraints`, `downstream_skills`, `open_questions`.
- **Repo-driven** (large change; HLD not required): read `{context_dir}/<FEATURE>_PLAN.contract.yaml` from `/understand`. If several plans exist, use the plan for this change — `summary`, `intent`, `scope`, `components`, `domains`, `constraints`, `risks`, `open_questions`.
- **Optional:** the other contract when both an HLD and a plan exist; `{context_dir}/SYSTEM_HLD.md` or `{context_dir}/<FEATURE>_PLAN.md` only when the contract leaves a boundary empty; `{context_dir}/PROJECT_STATE.md`.
- Do not require or look for `UNDERSTAND.contract.yaml`.

## Outputs

| Path | Change |
|------|--------|
| `{context_dir}/FEATURE_SLICES.md` | Created or replaced |
| `{context_dir}/FEATURE_SLICES.contract.yaml` | Created or replaced |

Do not edit `{context_dir}/SPEC.md`, `SYSTEM_HLD*`, `<FEATURE>_PLAN*`, or application code.

Markdown has three parts: a feature catalog table, a dependency view, and open questions. Prefer ≤ ~200 lines.

### Contract shape

```yaml
contract_version: "1"
artifact: feature_slices
workflow_profile: devflow
spec_path: {context_dir}/SPEC.md
system_hld_contract_path: {context_dir}/SYSTEM_HLD.contract.yaml  # null when repo-driven and no HLD
feature_plan_contract_path: null  # {context_dir}/<FEATURE>_PLAN.contract.yaml when repo-driven
summary: "<one paragraph: how the product is sliced>"
suggested_sequence: []  # every features[].id once, dependency order
features: []
  # - id: AUTH
  #   title: "Human-readable title"
  #   outcome: "<one sentence user or operator outcome>"
  #   depends_on: []
  #   primary_containers: []  # HLD logical_container ids, or plan component names
  #   in_scope: []
  #   out_of_scope: []
  #   traces_to: []
constraints_echo: []
open_questions: []
assumptions: []
  # id, statement, risk_if_wrong, confirm_via
```

Unknown scalars are null. Absent lists are empty arrays.

## Gates

Two routes. Pick from the inputs that exist. This is not a `/design` concern.

- HLD-driven, and `{context_dir}/SYSTEM_HLD.contract.yaml` is missing → stop and suggest `/system-hld`.
- Repo-driven, and `{context_dir}/<FEATURE>_PLAN.contract.yaml` is missing → stop and suggest `/understand`.
- Do not run before `/system-hld` when this effort requires an HLD.
- Do not replace `/design`. Horizontal catalogs ("all DB", "all APIs") are not features.

## Done when

- Each feature is one user- or operator-visible outcome that can go through `/design` → `/implement` on its own.
- Each id matches `^[A-Z][A-Z0-9_]{1,31}$` and is unique.
- `in_scope` and `out_of_scope` are concrete enough for `/design <FEATURE>` to start.
- `depends_on` lists only defined feature ids and is acyclic.
- `suggested_sequence` lists every feature id once, in dependency order.
- With an HLD, every `logical_containers` id is in some `primary_containers` or named in `open_questions`. With no HLD, features trace to plan `scope` and `components`.
- Features stay inside SPEC non-goals. Prefer fewer, larger verticals.
- Set `system_hld_contract_path` null when there is no HLD, and set `feature_plan_contract_path` on the repo-driven route.
- Chat states the paths, the feature count, numbered open questions, and the first `/design` target.

## Stop and ask when

- SPEC or the routing contract is too thin to name features. Write a short contract whose `open_questions` say what is missing. Do not invent features.
- A dependency cycle is not fixed by merging features or dropping an edge. Stop and name the cycle.
- More than 12 features. List merge candidates in `open_questions`. Do not merge silently.
- The human asked to keep named sections of an existing catalog. Merge only those sections. Otherwise replace.

## Next

`/design <FIRST_FEATURE>`, or the feature the human picks.

## Guidance

Use a dependency diagram when there are more than about five features; otherwise a table. Keep the contract under about 120 lines. Overflow goes to `open_questions`.
