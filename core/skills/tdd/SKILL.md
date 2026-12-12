---
name: tdd
description: >-
  Deprecated. /tasksplit derives TC-* cases and the task queue in one pass.
  This alias runs only the case step and does not write the task queue.
  Kept for one release. Prefer /tasksplit FEATURE.
---

# /tdd <FEATURE> — Cases only

**Deprecated.** Prefer `/tasksplit <FEATURE>`. That command writes the cases and the queue together and stops for one approval. This alias is kept for one release. It runs only `/tasksplit`'s case step.

Do not invoke before design approval.

## Inputs

- **Required:** `{context_dir}/<FEATURE>.contract.yaml` with `design_status: approved`.
- **Read:** `acceptance_criteria`, `delivery.needs_db`, `delivery.needs_api`, and `delivery.needs_tasks` on that contract.
- **Optional:** `{context_dir}/<FEATURE>_DB.contract.yaml` and `{context_dir}/<FEATURE>_API.contract.yaml` when those flags are true.
- The case rules and the test-case contract shape live in `/tasksplit`. Follow that case step only.

## Outputs

Write `{context_dir}/<FEATURE>_TDD.contract.yaml` using the case step in `/tasksplit`. Show the case matrix in chat.

Do not write `{context_dir}/<FEATURE>_TASKS.contract.yaml`.
Do not write `{context_dir}/<FEATURE>_TDD.md` unless the human asks.

No product code and no tests. This alias does not approve anything.

## Gates

- Missing or unapproved feature contract → stop. Complete `/design <FEATURE>` first.
- No acceptance criteria → stop and ask for a design refresh. Do not invent requirements.
- A delivery flag is true and the matching DB or API contract is missing → name that gap. Do not invent the contract.

## Done when

- Case traceability passes `devflow-ai validate`.
- The chat says this command is deprecated and names `/tasksplit <FEATURE>` as the next command.

## Next

`/tasksplit <FEATURE>` to write the queue and request the one approval. Do not start `/implement` from this alias.

## Guidance

No hints of its own. Follow the case step in `/tasksplit` and stop before the queue.
