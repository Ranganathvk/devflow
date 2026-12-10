---
name: grillme
description: >-
  Interview one question at a time and write only SPEC. Invoke /grillme spec
  or /grillme delta. /grillme hld and /grillme lld propose in chat and hand
  off to the skill that owns the artifact.
---

# /grillme [spec | hld | lld <FEATURE> | delta]

Outcome: `{context_dir}/SPEC.md` matches a shared product-level understanding and stays unapproved. For `hld` and `lld`, the chat holds a proposal and the owning skill writes the files. Stop when SPEC has no blocking open question, or when the human says stop.

## Inputs

- **Required every turn:** `{context_dir}/SPEC.md` in full.
- **Optional:** `{context_dir}/PROJECT_STATE.md` and `{context_dir}/FEATURE_SLICES.contract.yaml`.
- Chat is not the spec. Persist pasted SPEC text only for target `spec`, or when the human asks to save it.

## Outputs

| Target | May write |
|--------|-----------|
| `spec` | `{context_dir}/SPEC.md`. Product-level only (AGENTS.md). |
| `delta` on SPEC | `{context_dir}/SPEC.md`, after the first-reply gate. |
| `hld`, `lld`, and a delta on any other artifact | Chat proposal only. |

This skill owns SPEC refinement. `/system-hld` owns system shape. `/design` owns the feature contract.

Do not write `{context_dir}/SYSTEM_HLD.md` or `{context_dir}/SYSTEM_HLD.contract.yaml`.
Do not write `{context_dir}/<FEATURE>.contract.yaml` or `{context_dir}/<FEATURE>_DESIGN.md`.
Do not write `{context_dir}/<FEATURE>_DB.contract.yaml` or `{context_dir}/<FEATURE>_API.contract.yaml`.

No application code. Do not mark any artifact approved. Do not set `design_status`.

## Gates

- `spec` writes SPEC. `hld` proposes system-shape questions, then hands off to `/system-hld`. `lld` proposes feature questions, then hands off to `/design <FEATURE>`.
- No target in the args or the message → ask one question and do not edit. The choices are refine SPEC, or hand off to `/system-hld` or `/design <FEATURE>`.
- `lld` with no feature id → one question. Propose an id matching `^[A-Z][A-Z0-9_]{1,31}$`. Do not create the feature contract.
- **Delta** (`/grillme delta`, a pivot, or a new idea): grill only the changed idea. The first reply restates the delta, asks one question, and does not edit (a verbatim insert excepted).
- A SPEC delta may edit `{context_dir}/SPEC.md` after that gate. A delta about system shape or a feature stays in chat. Hand it to the owner.
- An answer that conflicts with SPEC → one resolution question. Edit SPEC only when the human changes intent.
- HLD and LLD sessions do not expand SPEC with design detail.

## Done when

- For `spec`: no blocking open question remains, or the human said stop. Every substantive edit maps to a human answer. SPEC stays product-level: no stack, API, schema, or module structure.
- For `hld` or `lld`: the chat holds the proposal and the next command is the owning skill. No HLD or feature file was written.
- The closing message names the files written, the open items, and the next command.

## Stop and ask when

- `{context_dir}/SPEC.md` is missing → stop. Point at `core/templates/SPEC.template.md`.
- SPEC cannot bound an HLD → one question: `/grillme spec`, or the human runs `/system-hld` and records explicit TBDs. Do not invent product scope.
- The delta is vague → one question before any write.

## Next

| After | Suggest |
|-------|---------|
| `spec` still thin | stay in `/grillme spec` |
| `spec` concrete and no system shape yet | `/system-hld` |
| `hld` proposal | `/system-hld` |
| `lld` proposal | `/design <FEATURE>` |

## Guidance

`/system-hld` owns `SYSTEM_HLD.md` and `SYSTEM_HLD.contract.yaml` and interviews when SPEC cannot bound the structure. `/design` owns the feature contract, the delivery flags, conditional DB and API contracts, and `design_status: approved`.
