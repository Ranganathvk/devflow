# Getting started

This guide walks through using **devflow** in a real project with **Cursor**. Other agents follow the same `core/` sources; adapter notes live under `adapters/<agent>/`.

## What you get

- **Bounded skills** (`/to-spec`, `/grillme`, `/system-hld`, `/implement`, …) instead of mega-prompts
- **Vertical feature delivery** — one slice end-to-end, not "all DB then all APIs"
- **Contract handoffs** — compact `*.contract.yaml` files downstream skills consume
- **Human ownership** — tests and merge quality stay with the human; built-in `/review` is optional (third-party review skills are fine)

Full product definition: [artifacts/SPEC.md](../artifacts/SPEC.md).

## Install as a plugin from GitHub

This repo is a **plugin marketplace** that ships one plugin (`devflow`)
containing every skill. Add the marketplace, then install the plugin.

**Cursor**

1. Open **Cursor → Plugins** and choose **Add marketplace** / **Import from
   repo** (Team marketplaces live in the Cursor dashboard).
2. Paste `https://github.com/Ranganathvk/devflow`.
3. Install **`devflow`** at **User** scope for all projects or **Project** scope
   for one workspace.
4. In the target project, run `/devflow-setup`.
5. Accept `artifacts` or choose another context folder.

**Claude Code**

```text
/plugin marketplace add Ranganathvk/devflow
/plugin install devflow@devflow-marketplace
```

Both read the manifests described in [Plugin packaging](#plugin-packaging). The
setup skill creates `devflow.context.yaml`, `SPEC.md`, and `PROJECT_STATE.md`
without overwriting existing files. Use the CLI installation below only when you
also want the framework sources and adapters copied into the consumer
repository.

## Plugin packaging

| File | Role |
|------|------|
| `.cursor-plugin/marketplace.json` | Cursor marketplace index; lists `devflow` with `source: ./core` |
| `.claude-plugin/marketplace.json` | Same index for Claude Code |
| `core/.cursor-plugin/plugin.json` | Cursor plugin manifest (plugin root is `core/`) |
| `core/.claude-plugin/plugin.json` | Claude Code plugin manifest |
| `core/skills/<name>/SKILL.md` | Skills, found by folder discovery inside the plugin root |

Because the plugin root is `core/`, skills need no manifest path — `core/skills/`
is the conventional `skills/` directory. Each skill's front-matter `name` must
match its folder name. After changing any of these, push to the tracked branch;
marketplaces re-index on push (or re-import to pick up brand-new plugins).

## Dev Loop (cheat sheet)

```text
Optional prelude: /to-spec | /grillme | /understand | /system-hld | /slice

Small change: /change
Core loop: /design FEATURE → /tasksplit → /implement
# optional: /review or a third-party review skill
```

Full guide: **[DEV_LOOP.md](DEV_LOOP.md)**.

## Option A — Use this framework repo as a template

1. **Clone** this repository (or use it as a GitHub template).
2. Open the repo in **Cursor**. Skills are under `.cursor/skills/` (synced from `core/skills/`).
3. Replace placeholders in `artifacts/SPEC.md`, or start with **`/to-spec <requirements.doc>`** / **`/grillme`**.
4. Run the Dev Loop stage by stage.

## Option B — Attach to an existing repository

From PowerShell (Windows):

```powershell
git clone https://github.com/YOUR_ORG/devflow.git
cd your-existing-app
..\devflow\installer\install.ps1 -TargetPath .
```

From bash (macOS / Linux):

```bash
git clone https://github.com/YOUR_ORG/devflow.git
cd your-existing-app
chmod +x ../devflow/installer/install.sh
../devflow/installer/install.sh .
```

The installer copies `core/` and `adapters/`, seeds `artifacts/`, and syncs `.cursor/`, `.claude/`, and `.github/skills/`. Skill folders without a `.devflow-managed` marker are left in place.

Or use the CLI:

```powershell
devflow-ai cursor install --scope repo
devflow-ai claude install --scope repo
devflow-ai copilot install --scope repo
```

### Context directory (custom name)

Workflow files live under a **context directory** at the repo root (default **`artifacts/`**).

**Recommended — one command (repo install):**

```powershell
cd C:\path\to\your-app
devflow-ai cursor install --scope repo --context-dir my-workflow
```

That writes `devflow.context.yaml`, creates `my-workflow/SPEC.md`, and syncs skills with `my-workflow/…` paths materialized in `.cursor/skills/`.

**Other ways to set the folder name:**

| Method | When to use |
|--------|-------------|
| `--context-dir my-workflow` on `devflow <agent> install` | Easiest; sets manifest + install in one step |
| `devflow.context.yaml` with `context_dir: my-workflow` | Commit the name in repo; then run install without `-c` |
| `DEVFLOW_CONTEXT_DIR=my-workflow` env var | CI or shell profile; overrides manifest |

**Then install skills** (if you did not use the CLI above):

```powershell
devflow-ai cursor install --scope repo      # this project
devflow-ai cursor install --scope global    # all Cursor projects (keeps {context_dir} token)
```

Canonical skills under `core/skills/` use **`{context_dir}/`**; repo install **materializes** it to your folder in agent mirrors.

Then run **`/change`** for a small fix in an existing repo, **`/understand`** when the change will be sliced or needs more than about 12 files, or **`/grillme spec`** when shaping a spec from scratch.

## Optional per-feature modules

| Command | When |
|---------|------|
| `/implement <TASK_ID>` | Explicit task invoke |
| `/security-review` | Optional security scan of uncommitted changes |
| `/change` | Bug fix or one-task feature: one approval, then implement and check |
| `/learn` | Deprecated alias. `/implement` appends lessons when they are durable |

All design work (questions, research, DB, API classification) runs inside **`/design`**.

**Lite path:** `/design <FEATURE>` with `needs_tasks: false` → `/implement <FEATURE>`. Optional `/slice` first when you need a feature catalog.

## Key folders after install

| Path | Purpose |
|------|---------|
| `devflow.context.yaml` | Context directory name for this repo |
| `artifacts/SPEC.md` | Your product spec (default context dir) |
| `artifacts/PROJECT_STATE.md` | Status, decisions, blockers |
| `artifacts/*.contract.yaml` | Machine-readable handoffs |
| `core/skills/` | Canonical skills (**edit here**) |
| `.cursor/skills/` | Cursor mirror (**run sync**) |
| `core/AGENTS.md` | Agent harness rules |

## Sync after editing skills

```powershell
.\installer\sync-cursor.ps1
```

```bash
./installer/sync-cursor.sh
```

## Tips

1. **Keep SPEC decisive** — `/grillme` aligns intent, not endless brainstorming.
2. **One feature at a time** — pick a slice, then run the core loop for that `FEATURE`.
3. **Trust contracts** — downstream skills read `*.contract.yaml`.
4. **Own merge quality** — tests and the review tool you actually use (PR, Ponytail, optional `/review`). The implement queue does not wait on `/review`.

## Next reads

- [DEV_LOOP.md](DEV_LOOP.md)
- [DELTA_PRINCIPLES.md](DELTA_PRINCIPLES.md)
- [core/AGENTS.md](../core/AGENTS.md)
- [adapters/cursor/README.md](../adapters/cursor/README.md)
