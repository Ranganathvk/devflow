---
name: grillme
description: >-
  Interview one question at a time and write only the artifact the human named:
  SPEC, system HLD, or one feature design. Invoke /grillme spec, /grillme hld,
  /grillme lld FEATURE, or /grillme delta.
---

# /grillme [spec | hld | lld <FEATURE> | delta]

Outcome: the named artifact matches a shared understanding and stays unapproved. Stop when that artifact has no blocking open question, or when the human says stop.

## Inputs

- **Required every turn:** `{context_dir}/SPEC.md` in full.
- **Read when the target is `hld` and the files exist:** `{context_dir}/SYSTEM_HLD.contract.yaml` and `{context_dir}/SYSTEM_HLD.md`.
- **Read when the target is `lld` and the files exist:** `{context_dir}/<FEATURE>.contract.yaml` and `{context_dir}/<FEATURE>_DESIGN.md`.
- **Optional:** `{context_dir}/FEATURE_SLICES.contract.yaml`, `{context_dir}/PROJECT_STATE.md`.

Chat is not the spec. Persist pasted SPEC text only for target `spec`, or when the human asks to save it.

## Outputs

| Target | May write | SPEC |
|--------|-----------|------|
| `spec` | `{context_dir}/SPEC.md` | Active target. Product-level only (AGENTS.md). |
| `hld` | `{context_dir}/SYSTEM_HLD.md`, `{context_dir}/SYSTEM_HLD.contract.yaml` | Read-only unless the human changes intent. Same keys as `/system-hld`. |
| `lld` | `{context_dir}/<FEATURE>_DESIGN.md`, `{context_dir}/<FEATURE>.contract.yaml` | Read-only unless the human changes intent. |

On `<FEATURE>.contract.yaml`, `lld` may set `summary`, `in_scope`, `out_of_scope`, `open_questions`, `assumptions`, `risks`, and `design.approach`, plus `contract_version`, `artifact`, `workflow_profile`, `feature_id`, and `title`. A new file may set `design_status: draft`.

Do not set `design_status: approved`. Do not set `delivery` or `design.compatibility`. Do not write `<FEATURE>_DB.contract.yaml` or `<FEATURE>_API.contract.yaml`.

No application code. Do not mark any artifact approved.

## Gates

- `spec`, `hld`, or `lld` in the args or the message selects that target. Otherwise ask one question and do not edit: refine SPEC, or hand off to `/system-hld` or `/design <FEATURE>`.
- `lld` with no feature id → one question. Propose an id matching `^[A-Z][A-Z0-9_]{1,31}$`. Create the design files only after the human confirms it.
- **Delta** (`/grillme delta`, a pivot, or a new idea): grill only the changed idea and its dependencies in the active artifact. The first reply restates the delta, asks one question, and does not edit (a verbatim insert excepted).
- An answer that conflicts with SPEC → one resolution question. Edit SPEC only when the human changes intent; otherwise keep the HLD or LLD consistent with SPEC.
- HLD and LLD sessions do not expand SPEC with design detail.

## Done when

- No blocking open question remains in the active artifact, or the human said stop.
- Every substantive edit maps to a human answer.
- Any SPEC edit stays product-level: no stack, API, schema, or module structure.
- The closing message names the files written, the open items, and the next command.

## Stop and ask when

- `{context_dir}/SPEC.md` is missing → stop. Point at `core/templates/SPEC.template.md`.
- SPEC cannot bound an HLD → one question: `/grillme spec`, or proceed with explicit TBDs in the HLD. Do not invent product scope.
- LLD would contradict an approved design → one resolution: replace, narrow, or defer.
- The delta is vague → one question before any write.

## Next

| After | Suggest |
|-------|---------|
| `spec` still thin | stay in `/grillme spec` |
| `spec` concrete and no system shape yet | `/system-hld` |
| `hld` written | `/slice` |
| `lld` written | `/design <FEATURE>` (approval stays with `/design`) |

## Guidance

Keep HLD prose near 200 lines and put unknowns in `open_questions`. `lld` fills clarify-level fields only. `/design` owns delivery flags, conditional DB and API contracts, and `design_status: approved`.
