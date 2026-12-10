# Delta principles (existing repos)

Short rules for evolving **existing** codebases. The workflow is **[DEV_LOOP.md](DEV_LOOP.md)** — skills implement these principles; do not use one mega-prompt.

## Locked rules

1. **Respect the codebase** — extend existing patterns; no speculative rewrites without approval.
2. **Surgical context** — IDE/search tools; no whole-repo dumps.
3. **Small bounded steps** — one design stage, one task, one implementation unit at a time.
4. **Files over chat** — `artifacts/SPEC.md`, `*_DESIGN.md`, contracts are durable state.
5. **Human approval gates** — after `/design` (or the `/change` plan) and before `/tasksplit` / `/implement`. Code review is optional and may be a third-party skill. A skill never approves its own output.
6. **Delta thinking** — smallest safe change; blast radius documented in SPEC **Current change**.
7. **Same command path everywhere** — `/change` for one small task, otherwise `/design` → `/tasksplit` → implement loop.

## When stuck

Stop and explain: unclear requirements, compat risk, unclear existing patterns, or blast radius too large. Do not guess.

## Historical note

The long step-by-step mega workflow was retired in favor of bounded skills. For detail see skill sources under `core/skills/` (especially `understand`, `design`, `implement`).
