---
name: to-spec
description: >-
  Synthesize {context_dir}/SPEC.md from a requirements document. No interview.
  Invoke /to-spec with a path or @-attached doc. Prefer /grillme spec when the
  source is thin or needs questions.
disable-model-invocation: true
---

# /to-spec <path>

Outcome: `{context_dir}/SPEC.md` holds product intent from the source, and every gap is an Open item. This skill does not approve SPEC.

## Inputs

- **Required:** a source document — a path, an `@`-attachment, or pasted requirements.
- **Optional:** an existing `{context_dir}/SPEC.md`, `{context_dir}/PROJECT_STATE.md`, and an in-repo glossary or ADRs.
- Section order and the in-SPEC / not-in-SPEC bar: `core/templates/SPEC.template.md`. Do not paste that template into the reply.

## Outputs

| Path | Change |
|------|--------|
| `{context_dir}/SPEC.md` | Created, replaced, or merged. Product intent only. |

Do not write HLD, LLD, contracts, or tickets.

- Replace an existing SPEC only when the human asked, or when it is empty or placeholder-heavy.
- Otherwise merge: keep locked decisions, update sections the new document supports, and list conflicts under Open items.

## Gates

- No source → ask once for a path or a paste, then stop. Do not invent a brief.
- Confirm product boundary and primary actors once. Apply a correction if the human gives one. No further interview.
- SPEC stays product-level (AGENTS.md). Stack, API, or schema in the source becomes a product implication or an Open item.
- Never mark `{context_dir}/SPEC.md` approved.

## Done when

- Every requirement traces to the source or an Open item.
- Stories and vocabulary come from the source or the repo glossary. A sparse source gets fewer stories, not padding.
- The chat names the path written, the source used, and the Open-item count.

## Stop and ask when

- The source was not provided.
- The boundary or actors you are about to write do not match the human's correction.

## Next

| SPEC | Suggest |
|------|---------|
| Thin or disputed | `/grillme spec` |
| Existing codebase | `/understand` |
| Concrete enough for system shape | `/system-hld` |
| One clear feature | `/design <FEATURE>` |

## Guidance

Point implementation and testing mechanics at Open items that name when they must be resolved (`/system-hld`, `/design`, `/tasksplit`). Do not start `/understand` unless the human asks.
