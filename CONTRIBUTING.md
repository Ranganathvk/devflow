# Contributing

Thank you for helping improve **devflow**. This repo is a **framework** (skills, contracts, templates, adapters)—not an application product.

## Where to edit

| Change | Edit here | Do not edit |
|--------|-----------|-------------|
| Skill workflow / prose | `core/skills/<name>/SKILL.md` | `.cursor/skills/`, `.claude/skills/`, `.github/skills/` (derived) |
| Agent harness rules | `core/AGENTS.md` | `.cursor/AGENTS.md`, `.claude/AGENTS.md` (derived) |
| Doc templates | `core/templates/` | — |
| Contract schemas | `core/contracts/` | — |
| Cursor discovery notes | `adapters/cursor/README.md` | — |
| Product spec for **this** framework | `artifacts/SPEC.md` | — |

After changing `core/`, run:

```powershell
.\installer\sync-cursor.ps1
```

```bash
chmod +x installer/sync-cursor.sh && ./installer/sync-cursor.sh
```

Commit both `core/` and the updated mirrors (`.cursor/`, `.claude/`, `.github/skills/`) so installed agents get the change without running sync. The sync script prunes only skill folders marked `.devflow-managed`. Unmarked folders are user skills and stay.

## Skill design rules

From [artifacts/SPEC.md](artifacts/SPEC.md):

- **Small and bounded** — no mega-skills; compose orchestration instead.
- **Explicit I/O** — required inputs, forbidden inputs, exact outputs, files mutated.
- **Contract handoffs** — major stages emit paired human doc + `*.contract.yaml`.
- **Context budget** — downstream skills consume contracts + SPEC, not full prior narratives.

Use [core/templates/SKILL.template.md](core/templates/SKILL.template.md) for new skills.

Model-specific hints belong in a skill's `## Guidance` section. Gates, contract keys, and stop rules do not. When a new model ships, refresh the skills in one PR titled `Refresh skills for <model>`: run the evals, compare `devflow-ai tokens --base <previous>`, and delete Guidance only where the no-guidance variant holds with zero safety failures. The steps, secrets, and empty baseline table are in [docs/WORKFLOW_EVALUATION.md](docs/WORKFLOW_EVALUATION.md).

```bash
devflow-ai eval --dry-run --all
devflow-ai validate
devflow-ai tokens
```

`AGENT_API_KEY` is required for a real eval run. Do not commit it. `workflow-consistency.yml` runs `validate` and `tokens` on every pull request. `skill-evals.yml` is manual plus monthly because it spends API budget.

## Pull request checklist

- [ ] Edits are under `core/` (or docs/adapters/installer as appropriate)
- [ ] `sync-cursor` run if skills or `core/AGENTS.md` changed
- [ ] No secrets, API keys, or `.env` files
- [ ] Skill remains ≤ ~200 lines of prose where applicable (per framework principle)
- [ ] README or GETTING_STARTED updated if user-facing behavior changed

## Reporting issues

Open a GitHub issue with:

- Agent/tool (Cursor, Claude Code, etc.)
- Slash command invoked
- Expected vs actual behavior
- Whether `artifacts/SPEC.md` and relevant `*.contract.yaml` exist

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).
