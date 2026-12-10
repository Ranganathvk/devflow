# core/contracts/

Canonical contract **schemas** and reference shapes used by framework skills and tooling.

## Scope (from `{context_dir}/SPEC.md`)

- This folder holds **framework-owned** definitions: schemas, reference shapes, and example skeletons that downstream skills consume.
- It is **not** the same as the per-project emitted artifacts produced by workflows (for example `AUTH.contract.yaml`, `SYSTEM_HLD.contract.yaml`). Those workflow outputs land in the consumer repo under paths defined by the emitting skill — typically inside `{context_dir}/` or a documented subfolder.

## Stability

Contract schemas are stability-critical: downstream automation depends on them, and churn here forces churn across every consuming skill. Treat schema changes as breaking unless explicitly additive.

`feature_plan.contract.yaml` is the `/understand` plan shape (`artifact: feature_plan`). It is not a task queue and it does not point at `UNDERSTAND.contract.yaml`. `understand.contract.yaml` remains only so older rollup files can still be recognized. Do not emit that rollup.

Schemas will be added in later increments per the SPEC bootstrap sequence.
