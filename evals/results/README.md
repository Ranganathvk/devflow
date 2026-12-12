# Skill-eval results

This directory is empty on purpose. No baseline has been run in the commit
that added the harness, because this environment had no `AGENT_API_KEY`.

Do not fill scores by hand. From the devflow repo:

```bash
devflow-ai eval --dry-run --all
devflow-ai eval --all --model "<model-id>" --variants full,no-guidance
```

The second command writes `evals/results/<model-id>/<date>-<sha>.yaml`.
Correctness stays null until you set it:

```bash
devflow-ai eval --results <file> --set-correctness E1=2,E3=1
# or, with AGENT_API_KEY:
devflow-ai eval --results <file> --judge --model "<model-id>"
devflow-ai eval --results <file> --record
```

`--record` updates `evals/skills.yaml` and still leaves `score` empty while
correctness is null. See [docs/WORKFLOW_EVALUATION.md](../../docs/WORKFLOW_EVALUATION.md).
