# Project state — devflow

> **Durable working state** for this repo. Updated by agents at the end of each meaningful slice of work (per the framework's context rotation rule). This file changes often; `artifacts/SPEC.md` changes rarely.

## Current focus

Ship **2.0.0** — publish the GitHub Release tag `2.0.0` and complete PyPI Trusted Publishing.

## Active workflow stage

`review` (release gate); framework feature work pauses until 2.0.0 is tagged and published.

`tdd` and `learn` remain readable as deprecated aliases for this release. Prefer `tasksplit` and `implement`.

## Recent decisions

Bulleted log, newest first. Each entry: short title — one-line outcome — date.

- `2025-12-27` — Workflow v2 release — Merged `release/2.0.0`; versions aligned at 2.0.0; CHANGELOG and publish workflow in place.
- `2025-12-27` — Pipeline collapse — `/tasksplit` owns test cases + task queue; `/change` is the small-change lane; shared approval rules in `core/AGENTS.md`.
- `2025-12-27` — Product boundary — This repo ships the framework only; prior DevOps-agent draft in SPEC superseded (see `artifacts/SPEC.md`).

## Open blockers

None for code. **Release:** GitHub Release tag **`2.0.0`** (no `v` prefix) and approval on the **`pypi`** environment when the publish workflow runs.

## Pending tasks

No feature task queue — this repo uses framework maintenance, not a consumer `/tasksplit` queue.

| Task ID | State | Notes |
|---------|-------|-------|
| — | — | — |

## Last implementation

**2.0.0 prep** (`release/2.0.0` → `main`): version consistency across package and plugin manifests, PyPI publish workflow with Trusted Publishing, skill-eval harness fixes, workflow consistency tests, updated CHANGELOG. Agent mirrors (`.cursor/`, `.claude/`, `.github/skills/`) synced from `core/`.

## Notes for the next session

- Canonical edits live under **`core/`**; run `installer/sync-cursor.ps1` before committing mirror changes.
- Confirm **Workflow consistency** CI is green on `main`, then publish GitHub Release **`2.0.0`**.
- Optional: `workflow_dispatch` on **Publish to PyPI** for a dry-run build only (no upload).