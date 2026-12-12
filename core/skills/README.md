# core/skills/

Canonical home of all framework skills. Each skill is a folder containing at least a `SKILL.md` (front-matter + workflow prose) and any helper assets.

## Authoring rules (from `{context_dir}/SPEC.md`)

- Skills are **modular and reusable** — small, bounded, composable.
- Each `SKILL.md` defines an outcome, inputs, outputs (including the contract shape), gates, done-when conditions, and when to stop. Shared rules live in `core/AGENTS.md`, not in every skill. A short Guidance section holds model-specific hints. The refresh process deletes a hint only when evals show the model does it unprompted.
- **No mega-skills** at the dev-facing layer — orchestrators hide internal stages.
- Use the template at `core/templates/SKILL.template.md` to bootstrap a new skill.

## Dev Loop — [DEV_LOOP.md](../../docs/DEV_LOOP.md)

### Optional prelude

| Skill | Path |
|-------|------|
| `/to-spec` | `core/skills/to-spec/SKILL.md` |
| `/grillme` | `core/skills/grillme/SKILL.md` |
| `/understand [change]` | `core/skills/understand/SKILL.md` |
| `/system-hld` | `core/skills/system-hld/SKILL.md` |
| `/slice` | `core/skills/slice/SKILL.md` |

### Core loop (per feature)

| Skill | Path |
|-------|------|
| `/design <FEATURE>` | `core/skills/design/SKILL.md` |
| `/tasksplit <FEATURE>` | `core/skills/tasksplit/SKILL.md` |
| `/implement [FEATURE \| TASK_ID]` | `core/skills/implement/SKILL.md` |
| `/change` | `core/skills/change/SKILL.md` |
| `/review [TASK_ID]` | `core/skills/review/SKILL.md` *(optional)* |

### Advanced / partial

| Skill | Path |
|-------|------|
| `/devflow-setup` | Initialize a project after plugin installation |
| `/security-review` | Uncommitted-change security scan (optional) |
| `/tdd <FEATURE>` | Deprecated alias. Case step only; prefer `/tasksplit` |
| `/learn` | Deprecated alias. Appends `LEARNINGS.md`; `/implement` does this when a lesson is durable |

## Derived locations

Skills under this folder are materialized to per-agent locations (for example `.cursor/skills/<name>/SKILL.md`) by the installer; see `adapters/<agent>/` for the discovery convention each tool uses.
