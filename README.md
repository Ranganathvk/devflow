# devflow

A **public, reusable AI engineering workflow framework** for coding agents (Cursor, Claude Code, Codex, Windsurf, Copilot, and compatible tools). It replaces mega-prompts with **bounded skills**, **contract-based handoffs**, and **human approval gates**.

> This repository ships the **framework only** — not a sample application. Attach it to any project and drive work through slash-command skills.

**Documentation index:** [docs/README.md](docs/README.md)  
**Dev Loop:** [docs/DEV_LOOP.md](docs/DEV_LOOP.md)  
**Install & setup:** [docs/GETTING_STARTED.md](docs/GETTING_STARTED.md)

---

## Install in Cursor from GitHub

No CLI or repository clone is required for Cursor. The repo is a plugin
marketplace, so add it as a marketplace first, then install the plugin from it:

1. Open **Cursor → Plugins** and choose **Add marketplace** / **Import from
   repo** (Team marketplaces live in the Cursor dashboard).
2. Paste `https://github.com/Ranganathvk/devflow`.
3. Install the **`devflow`** plugin from the imported marketplace, at **User**
   (all projects) or **Project** scope.
4. Open the target project and run **`/devflow-setup`** once.
5. Choose the context folder (recommended: `artifacts`), then begin with
   `/to-spec <path>` or `/grillme spec`.

Claude Code reads the same repo — `/plugin marketplace add Ranganathvk/devflow`
then `/plugin install devflow@devflow-marketplace`.

Plugin installation provides the skills. `/devflow-setup` creates only:

```text
devflow.context.yaml
artifacts/SPEC.md
artifacts/PROJECT_STATE.md
```

Existing files are preserved. Workflow contracts are created later, only when
their corresponding skills run.

---

## Install (CLI)

The **`devflow-ai`** Python package (`pip install devflow-ai`) attaches the framework to any repository and syncs agent skills for **Cursor**, **Claude Code**, and **GitHub Copilot**.

### What install does

| Step | Repo install (`--scope repo`) | Global install (`--scope global`) |
|------|-------------------------------|-----------------------------------|
| Framework | Copies `core/`, `adapters/` | — |
| Context folder | Creates `<context-dir>/` + seeds `SPEC.md`, `PROJECT_STATE.md`, `contracts/` | — |
| Manifest | Writes `devflow.context.yaml` | — |
| Agent skills | Syncs to `.cursor/`, `.claude/`, or `.github/skills/` | Syncs to `~/.cursor/`, `~/.claude/`, or `~/.copilot/` |
| Paths in skills | Materializes `{context_dir}/` → your folder name | Keeps `{context_dir}/` token (per-repo resolve) |

**Context directory** — where workflow files live (`SPEC.md`, contracts, design docs). **Default: `artifacts/`** if you do not pass `--context-dir` or set an override.

| Override | How |
|----------|-----|
| CLI flag | `--context-dir my-folder` (or `-c`) |
| Repo file | `devflow.context.yaml` → `context_dir: my-folder` |
| Environment | `DEVFLOW_CONTEXT_DIR=my-folder` |

Priority: env → manifest → default **`artifacts`**.

### End-to-end commands

**1. Install the `devflow-ai` CLI** (once per machine, from a clone of this repo):

```powershell
git clone https://github.com/Ranganathvk/devflow
cd devflow
uv sync
```

```bash
git clone https://github.com/Ranganathvk/devflow
cd devflow
uv sync
```

**2. Attach to your application repo** (default context folder `artifacts/`):

```powershell
cd C:\path\to\your-app
uv run --project C:\path\to\devflow devflow-ai install --scope repo
```

Or after `uv sync` inside the devflow repo with venv activated:

```powershell
cd C:\path\to\your-app
devflow-ai install --scope repo
```

Equivalent per-agent form: `devflow-ai cursor install --scope repo`

**3. Custom context folder** (optional — otherwise defaults to `artifacts/`):

```powershell
devflow-ai cursor install --scope repo --context-dir my-workflow
```

**4. Other agents** (same flags):

```powershell
devflow-ai claude install --scope repo
devflow-ai copilot install --scope repo
```

**5. Global skills** (all projects for that agent — no per-repo `SPEC.md`):

```powershell
devflow-ai cursor install --scope global
```

**6. Interactive mode** (prompts repo vs global if you omit `--scope`):

```powershell
devflow-ai cursor install
```

### After install

```text
your-app/
├── devflow.context.yaml      # context_dir: artifacts (or your custom name)
├── artifacts/                # default context folder
│   ├── SPEC.md               # edit this — your product spec
│   ├── PROJECT_STATE.md
│   └── contracts/            # reference schemas (from core/contracts)
├── core/                     # canonical framework (from install)
├── adapters/
└── .cursor/                  # Cursor: AGENTS.md + skills (derived)
    ├── AGENTS.md
    └── skills/
```

1. Edit **`artifacts/SPEC.md`** (or `<your-folder>/SPEC.md` if you used `-c`).
2. Open the repo in Cursor / Claude / VS Code.
3. Run prelude skills as needed: **`/grillme`**, **`/understand`**, …
4. For a bug fix or one-task feature, run **`/change`**. Otherwise run the core loop: **`/design`** → **`/tasksplit`** → **`/implement`**. `/review` is optional (or use a third-party review skill). `/tdd` and `/learn` remain as deprecated aliases for one release.

**Re-sync** after editing `core/skills/` or `core/AGENTS.md`:

```powershell
devflow-ai cursor install --scope repo
# or: .\path\to\devflow\installer\sync-cursor.ps1
```

### Legacy installer scripts

PowerShell/bash scripts under `installer/` do the same repo attach without the CLI. See [installer/README.md](installer/README.md).

### Clean reinstall

Three layers can be installed independently: the **CLI package**, a **repo attach**, and **global agent skills**.

#### A. Rebuild the CLI (this repo clone)

```powershell
cd C:\path\to\devflow

# Remove old venv + editable install (cleanest)
Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue

# Rebuild and install into a fresh venv
uv sync
```

Or uninstall only the package and resync:

```powershell
cd C:\path\to\devflow
uv pip uninstall devflow-ai
uv sync
```

Build a wheel (optional):

```powershell
uv build
# output under dist/
```

Verify:

```powershell
uv run devflow-ai version
```

**Troubleshooting:**

| Error | Fix |
|-------|-----|
| `No such option: --scope` | Old `devflow.exe` on PATH — `uv tool uninstall devflow`, then reinstall `devflow-ai` |
| `Cannot locate framework files (core/)` | Global install missing bundled `core/` — rebuild and reinstall: `uv tool install --force C:\path\to\devflow` |
| Works only with `uv run` | Same as above, or set `DEVFLOW_FRAMEWORK_ROOT=C:\path\to\devflow` |

```powershell
cd C:\path\to\devflow
uv sync
uv tool install --force .
devflow-ai install --scope repo   # should work from any directory
```

From a clone without global install: `uv run devflow-ai install --scope repo`

#### B. Remove framework from an application repo

From the **consumer** repo (not the devflow framework clone), delete install outputs. **Back up** anything you edited (e.g. `artifacts/SPEC.md`) first.

```powershell
cd C:\path\to\your-app

Remove-Item -Recurse -Force core, adapters -ErrorAction SilentlyContinue
Remove-Item -Force devflow.context.yaml -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .cursor -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .claude -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force .github\skills -ErrorAction SilentlyContinue
# Only if Copilot install copied harness to repo root and you want it gone:
# Remove-Item -Force AGENTS.md
```

Keep or delete the context folder (`artifacts/` by default) depending on whether you want to preserve `SPEC.md` and contracts.

Reattach:

```powershell
devflow-ai cursor install --scope repo
# add: --context-dir my-folder  if not using default artifacts/
```

#### C. Remove global (user-level) agent skills

```powershell
# Cursor — removes devflow-synced skills and harness (back up if customized)
Remove-Item -Recurse -Force $env:USERPROFILE\.cursor\skills -ErrorAction SilentlyContinue
Remove-Item -Force $env:USERPROFILE\.cursor\AGENTS.md -ErrorAction SilentlyContinue

# Claude Code
Remove-Item -Recurse -Force $env:USERPROFILE\.claude\skills -ErrorAction SilentlyContinue
Remove-Item -Force $env:USERPROFILE\.claude\AGENTS.md -ErrorAction SilentlyContinue

# GitHub Copilot
Remove-Item -Recurse -Force $env:USERPROFILE\.copilot\skills -ErrorAction SilentlyContinue
Remove-Item -Force $env:USERPROFILE\.copilot\AGENTS.md -ErrorAction SilentlyContinue
```

Reinstall global skills:

```powershell
devflow-ai cursor install --scope global
```

#### Full refresh (CLI + your app)

```powershell
# 1. Rebuild CLI
cd C:\path\to\devflow
Remove-Item -Recurse -Force .venv -ErrorAction SilentlyContinue
uv sync

# 2. Clean consumer repo (backup SPEC first!), then reinstall
cd C:\path\to\your-app
devflow-ai cursor install --scope repo
```

---

## Your product spec (`artifacts/SPEC.md`)

All workflows treat **`artifacts/SPEC.md`** as the durable source of truth — not one-off chat text. The context folder name is configurable via **`DEVFLOW_CONTEXT_DIR`** or **`devflow.context.yaml`** (default: `artifacts/`).

| You do | Agent does |
|--------|------------|
| Edit or paste your requirements into `artifacts/SPEC.md` before a session | Reads that file on every skill |
| Attach the file in chat (e.g. `@artifacts/SPEC.md` in Cursor) when invoking a skill | Uses your file as input; does not rely on a vague slash command alone |
| Add a **Current change** section with the feature you want (or let `/understand` help write it) | Updates the same file in place (grill-style Q&A) |

**Existing repo, small change:** `/change` investigates and, after one approval, implements. **Larger change:** put it in `SPEC.md`, then `/understand` when it will be sliced or needs more than about 12 files.

**New product:** start from `core/templates/SPEC.template.md`; `/grillme` interviews you and keeps refining **`SPEC.md`**.

## Why use it

| Problem | How this framework helps |
|---------|---------------------------|
| AI rewrites legacy code blindly | `/understand` captures layout + conventions from the real repo |
| Giant uncontrolled codegen | `/implement` runs **one** task per invocation |
| Context window overload | Skills consume compact `*.contract.yaml`, not full chat history |
| No audit trail for AI plans | `/design` writes `*_DESIGN.md`; `/tasksplit` writes the task queue |
| Architecture drift | `/system-hld` + `/slice` lock system shape before feature work |

---

## Dev Loop

One workflow for all projects. **Optional prelude** skills depend on repo state — pick what you need.

```text
Optional prelude:
  /to-spec | /grillme spec | /understand | /system-hld | /slice

Small change:
  /change

Core loop (per feature):
  /design <FEATURE> → /tasksplit → /implement
```

```mermaid
flowchart TB
  subgraph prelude [Optional prelude]
    TSPEC[to-spec]
    G[grillme]
    U[understand]
    H[system-hld]
    SL[slice]
  end
  subgraph fast [Small change]
    CH[change]
  end
  subgraph core [Core loop]
    D[design]
    TS[tasksplit]
    I[implement]
  end
  TSPEC --> G
  TSPEC --> H
  G --> D
  U --> D
  H --> SL --> D
  SL --> D
  CH --> I
  D --> TS --> I
```

### Which prelude to run

| Situation | Start with |
|-----------|------------|
| Requirements / PRD already exists | `/to-spec` (synthesis into a product SPEC; adapted from [mattpocock/skills](https://github.com/mattpocock/skills) `to-spec`) |
| Spec vague or empty | `/grillme` |
| Bug fix or one-task feature | `/change` |
| Existing codebase, large or heading to `/slice` | `/understand` + `@artifacts/SPEC.md` |
| New product / system shape | `/to-spec` or `/grillme` → `/system-hld` → `/slice` |
| Large multi-part change | `/slice` after `/understand` (`<FEATURE>_PLAN.contract.yaml`) or HLD (`SYSTEM_HLD.contract.yaml`) |

### Core commands

| Command | What it does |
|---------|----------------|
| `/design <FEATURE>` | Per-feature design (incremental or bundled) |
| `/tasksplit <FEATURE>` | `TC-*` cases and the task queue, one approval |
| `/implement` | Next pending task, or lite FEATURE (marks `done` on success; appends a lesson when one is durable) |
| `/change` | Small change: one chat plan, one approval, then implement and check |
| `/review` | Optional Devflow checklist (or use a third-party review skill) |
| `/security-review` | Optional uncommitted-change security scan (linters / SAST + semantic) |
| `/tdd <FEATURE>` | Deprecated for one release. Case step only; prefer `/tasksplit` |
| `/learn` | Deprecated for one release. Appends `LEARNINGS.md`; `/implement` does this when a lesson is durable |

### Approval gates

1. **Design** — Explicit whole-design approval; `design_status: approved` before `/tasksplit`. Do not approve while `design.compatibility.blocking` is true. `/change` uses the same rule for its lite contract.
2. **Tasks** — `tasks_status: approved` on `<FEATURE>_TASKS.contract.yaml` before queued `/implement`. `/implement` also stops when `design.compatibility.blocking` is true.
3. **Code quality** — human-owned (tests, PR, optional `/review` or Ponytail). Not a queue gate.

### Example (existing repo)

```text
/change OTP_LOGIN
# chat plan, then explicit approval, then the edit

# larger change
/understand @artifacts/SPEC.md
/design OTP_LOGIN
# design approved
/tasksplit OTP_LOGIN
# cases and tasks approved together
/implement
# optional: /review or a third-party review skill
```

Detail: [docs/DEV_LOOP.md](docs/DEV_LOOP.md). Existing-repo principles: [docs/DELTA_PRINCIPLES.md](docs/DELTA_PRINCIPLES.md).

---

## Quick start (Cursor)

```powershell
cd C:\path\to\your-app
devflow-ai install --scope repo
```

1. Edit **`artifacts/SPEC.md`**; attach **`@artifacts/SPEC.md`** and run prelude skills as needed (`/understand`, `/grillme`, …).
2. **`/change`** for a small fix, or **`/design <FEATURE>`** → approve → **`/tasksplit`** → approve tasks.
3. Loop **`/implement`** until the queue is empty. Review is optional.

Full install options: [Install (CLI)](#install-cli) above. Skills live under `.cursor/skills/` after install (synced from `core/skills/`).

---

## Slash commands (full list)

See [core/skills/README.md](core/skills/README.md). Canonical sources: [`core/skills/`](core/skills/). After editing, run **`installer/sync-cursor.ps1`**.

---

## Repository map

```text
devflow/
├── devflow.context.yaml  # context_dir (default: artifacts)
├── artifacts/            # workflow context (configurable)
│   └── SPEC.md           # Your product spec — edit or @-attach in chat
├── devflow_ai/           # Python CLI package (PyPI: devflow-ai)
├── core/
│   ├── AGENTS.md         # Canonical agent harness (edit here)
│   ├── skills/           # Canonical SKILL.md modules
│   ├── templates/
│   ├── contracts/
│   └── hooks/
├── adapters/
├── installer/
├── docs/                 # DEV_LOOP, GETTING_STARTED, …
└── examples/
```

**Rule:** Edit **`core/`** only. Run **`installer/sync-cursor.ps1`** to refresh `.cursor/`. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Multi-agent support

| Agent | Adapter notes |
|-------|----------------|
| Cursor | [adapters/cursor/README.md](adapters/cursor/README.md) |
| Claude Code | [adapters/claude/README.md](adapters/claude/README.md) |
| Codex | [adapters/codex/README.md](adapters/codex/README.md) |
| Windsurf | [adapters/windsurf/README.md](adapters/windsurf/README.md) |
| Copilot | [adapters/copilot/README.md](adapters/copilot/README.md) |

## Design principles

1. **No mega prompts** — small composable skills  
2. **Files over chat** — plans and contracts in `artifacts/`  
3. **Human code ownership** — explicit approval before implement; review is optional (any tool)  
4. **Delta thinking** — smallest safe change, match existing conventions ([DELTA_PRINCIPLES.md](docs/DELTA_PRINCIPLES.md))  
5. **Contract-based handoff** — human doc + `.yaml` contract per stage  
6. **Vertical tasks** — one `FEATURE:Cn` at a time  

## Status

**2.0.0 (workflow v2)** — Bounded skills, contract handoffs, `/tasksplit` + `/change`, CLI (`devflow-ai`), Cursor/Claude plugin marketplace, and PyPI (`devflow-ai`). See [CHANGELOG.md](CHANGELOG.md) and [artifacts/SPEC.md](artifacts/SPEC.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
