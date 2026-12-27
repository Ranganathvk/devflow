# Changelog

All notable changes to devflow are recorded here. Release tags have no leading `v` (for example `2.0.0`).

## 2.0.0

Workflow v2. Changes since `1.0.0`, taken from git history (`git log 1.0.0..HEAD`).

### Workflow and skills

- Reduced the default workflow artifacts and aligned the design artifact policy and `SPEC.md` with the reduced artifact policy (#1).
- Streamlined the brownfield understanding workflow and batched feature design while keeping the approval gates (#1).
- Reconnected `/slice` and `/implement` to the contracts the other skills write: repo-driven `/slice` requires the feature-plan contract, and `/implement` stops while `design.compatibility.blocking` is true (#2).
- Slimmed seven skills by moving repeated context, evidence, approval, and handoff rules into the shared `AGENTS.md`. Contract keys, gates, and handoffs are unchanged (#3).
- Collapsed the pipeline into `/tasksplit`, `/implement`, and `/change`. `/tasksplit` now derives the `TC-*` test cases and the task queue in one approval, and `/change` is the one-approval lane for a small change. `/grillme` no longer writes artifacts owned by `/system-hld` or `/design` (#4).
- Tightened approval gates so skills stop for a human: shared harness rules forbid self-approving contracts, editing source while a queue is still draft, and finishing before required files exist (#8).

### Installer

- Repo sync marks the skill folders it writes with `.devflow-managed` and prunes only marked folders that are no longer in `core/skills/`. Unmarked folders are treated as user skills and left in place. Sync now covers `.cursor/`, `.claude/`, and `.github/skills/`.

### Tooling and checks

- Added workflow consistency checks and an evaluation rubric, and resynced the agent harness mirrors (#1). The consistency tests fail when a skill reads a contract artifact or field that no skill writes (#2).
- Added `devflow-ai validate`, `devflow-ai tokens`, and `devflow-ai eval`, plus the skill refresh harness with the Python (FastAPI) eval fixture and scenarios E1–E8, so skills can be re-checked when a new model arrives (#5).
- Skill evals record why each run ended and do not score a run that stopped early (#6). Incomplete runs warn instead of failing the job unless `fail-on-incomplete` is set.
- Skill evals remind the model to return missing contracts, and retry once without `temperature` when a model rejects it (#7).
- A done reply that contains question text is treated as a summary, not a question (#9).
- The eval harness sends each phase's invoke line and feature-id rule to the model, and the generic fallback reply no longer reads as approval. E3 can finish without approval, and E4 no longer collides with the fixture's saved-search handler (#10).
- Added a version-consistency check to the workflow-consistency tests. CI fails if `pyproject.toml`, `devflow_ai/__init__.py`, the Cursor and Claude plugin manifests, or `uv.lock` disagree on the version.
- Added a PyPI publish workflow that uses Trusted Publishing on a published GitHub Release. It checks that the release tag matches the repo version, builds and smoke-tests the distributions, and waits for approval on the `pypi` environment before uploading.

### Migration

- `/tdd` and `/learn` remain available as deprecated aliases for this release. `/tdd` runs only the case step of `/tasksplit`, and `/learn` only appends lessons for a completed task. Prefer `/tasksplit` and `/implement`.
- The package and plugin versions are now `2.0.0`. Before this release they had drifted apart (`pyproject.toml` 0.1.2, plugin manifests 0.1.1, `devflow_ai/__init__.py` 0.1.0).
