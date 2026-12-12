---
name: devflow-setup
description: >-
  Initializes Devflow in the current repository after the plugin is installed.
  Creates devflow.context.yaml, SPEC.md, and PROJECT_STATE.md without
  overwriting existing files. Use when setting up Devflow in a project.
disable-model-invocation: true
---

# /devflow-setup — Initialize this project

Outcome: the repo has a context manifest, `{context_dir}/SPEC.md`, and `{context_dir}/PROJECT_STATE.md`, and nothing that already existed was overwritten.

## Inputs

- The current workspace, which must be the project root.
- An existing `devflow.context.yaml` when one is present. Read `context_dir` from it.
- Templates bundled with this skill: [the manifest](references/devflow.context.template.yaml), [the SPEC template](references/SPEC.template.md), and [the state template](references/PROJECT_STATE.template.md). Those copies match `core/templates/` in the framework repo.

## Outputs

| Path | When |
|------|------|
| `devflow.context.yaml` | Missing. Includes `context_dir` and a `checks` list for `/implement` and `/change`. |
| `<context_dir>/SPEC.md` | Missing |
| `<context_dir>/PROJECT_STATE.md` | Missing. Replace the `{context_dir}` token with the resolved folder name. |

Create the context directory when it is missing.

Do not create reference contracts. Workflow skills create contracts only when they are needed.

## Gates

- Never overwrite or merge an existing manifest, SPEC, or project-state file.
- Never copy `core/`, `.cursor/skills/`, or adapter files into the project.
- Never initialize outside the current workspace.
- If the workspace root is unclear, ask before writing.
- If `devflow.context.yaml` is missing, ask for a context folder name and recommend `artifacts`.

## Done when

- The chat lists paths created and paths preserved.
- The next command matches the repo:
  - Application source is already present and the change is small → `/change`.
  - Application source is present and the change will be sliced, or it needs more than about 12 files → `/understand`.
  - A requirements document exists → `/to-spec <path>`.
  - Otherwise → `/grillme spec`.

## Stop and ask when

- The workspace root is unclear.
- A manifest, SPEC, or project-state file already exists and the human expected it to be replaced. Leave it untouched.

## Expected result

```text
<project>/
├── devflow.context.yaml
└── artifacts/                 # or the chosen context_dir
    ├── SPEC.md
    └── PROJECT_STATE.md
```

## Guidance

When the repo already contains application code, suggest `/change` for a bug fix or one-task feature and `/understand` when the work will be sliced or needs more than about 12 files. Put commands the project can already run in `checks`.
