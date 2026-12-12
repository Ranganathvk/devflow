---
name: learn
description: >-
  Deprecated. /implement appends durable lessons to LEARNINGS.md when they
  come up. This alias only appends that section for a completed task.
  It does not write a LEARN contract. Kept for one release.
---

# /learn <TASK_ID>

**Deprecated.** `/implement` appends lessons when something durable came up. This alias is kept for one release so an older completed task, or an aborted attempt, can still be recorded.

## Inputs

- **Required:** `<TASK_ID>` matching `^[A-Z][A-Z0-9_]{1,31}:C[1-9][0-9]*$`.
- **Required for a completed task:** that row `status: done` on `{context_dir}/<FEATURE>_TASKS.contract.yaml`.
- **Aborted:** the human asked for lessons without a completed task. Skip claims that the work was verified.
- **Optional:** `{context_dir}/<FEATURE>_C<n>_REVIEW.contract.yaml`.
- Do not invent incidents the task, the diff, or a review artifact do not support.

## Outputs

Append `{context_dir}/LEARNINGS.md` under `## <YYYY-MM-DD> — <TASK_ID>`. One to three bullets. Append only.

Do not write `{context_dir}/<FEATURE>_C<n>_LEARN.contract.yaml`.
Do not rewrite earlier dated sections.

## Gates

- The task is not `done` and the human did not ask for aborted lessons → stop. Finish `/implement` first.
- `{context_dir}/LEARNINGS.md` is already long → append only, and suggest an archive past about 500 lines.

## Done when

- The new dated section is the only edit to `{context_dir}/LEARNINGS.md`.
- The chat names the path, the top lesson, and that `/implement` now owns this append.

## Next

`/implement` when the queue still has pending work. Otherwise stop.

## Guidance

Append the dated section and stop. One to three bullets. Do not restate a lesson already in the file.
