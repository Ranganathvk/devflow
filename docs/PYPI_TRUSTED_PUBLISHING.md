# PyPI Trusted Publishing (devflow-ai)

The **Publish to PyPI** workflow (`.github/workflows/publish.yml`) uploads with [OIDC](https://docs.pypi.org/trusted-publishers/), not a long-lived API token. If upload fails with `invalid-publisher`, PyPI does not have a trusted publisher that matches the token claims from GitHub.

## Required PyPI publisher settings

On [pypi.org/manage/project/devflow-ai/publishing/](https://pypi.org/manage/project/devflow-ai/publishing/), add or fix a **trusted publisher**:

| Field | Value |
|--------|--------|
| PyPI project name | `devflow-ai` |
| Owner | `Ranganathvk` |
| Repository name | `devflow` |
| Workflow filename | `publish.yml` |
| Environment name | `pypi` |

The publish job uses GitHub environment **`pypi`**, so the OIDC subject includes `environment:pypi`. Either set **Environment name** to `pypi` on PyPI as above, or leave environment blank on PyPI only if you remove the environment from the workflow (not recommended — you lose the approval gate).

Common failures after a repo rename: publisher still points at **`agentic-dev-os`** instead of **`devflow`**.

## Claims to match (debug output)

When PyPI rejects a token, it prints claims similar to:

```text
sub: repo:Ranganathvk/devflow:environment:pypi
repository: Ranganathvk/devflow
repository_owner: Ranganathvk
repository_owner_id: 9320219
workflow_ref: Ranganathvk/devflow/.github/workflows/publish.yml@refs/tags/2.0.0
environment: pypi
```

Your PyPI publisher must match **owner**, **repository**, **workflow filename**, and **environment** (if the workflow uses one).

## Publish 2.0.0 after fixing PyPI

1. Fix the trusted publisher on PyPI (table above).
2. GitHub → **Actions** → failed **Publish to PyPI** run for release `2.0.0` → **Re-run failed jobs**  
   Or run **Publish to PyPI** manually with **Upload to PyPI** enabled (`workflow_dispatch`).
3. Approve the **`pypi`** environment when GitHub prompts.
4. Confirm [pypi.org/project/devflow-ai/](https://pypi.org/project/devflow-ai/) lists version **2.0.0**.

## GitHub environment

Repo **Settings → Environments → `pypi`**: optional reviewers so upload waits for approval before OIDC is used for PyPI.