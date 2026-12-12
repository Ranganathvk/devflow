---
name: <skill-slug>
description: >-
  What this skill does and when to invoke it, in one sentence.
---

# /<skill-slug> <args>

Outcome: <the artifact and the state it ends in, one sentence>.

Shared rules (context directory, evidence, questions, approval, handoff) live in `core/AGENTS.md`. Do not copy them into the skill.

`## Inputs` and `## Outputs` are load-bearing. The workflow consistency check treats those sections as contract reads and writes. Keep `*.contract.yaml` paths in backticks. Put keys this skill writes in a `yaml` fence. Put a negation on its own line (`do not` / `never` plus create, write, emit, require, or look) so a forbidden path is not recorded as a read or a write.

## Inputs

Required and optional paths, and the contract fields this skill reads.

## Outputs

Paths this skill may create or replace. No other files. Markdown views are optional and derived from the contract.

```yaml
contract_version: "1"
artifact: <artifact>
workflow_profile: devflow
# keys and enums only
```

## Gates

What must hold before starting, and what to do when a gate fails. Status changes and approval rules go here.

Approval fields and contract shape (exact feature id, valid YAML, `AC-<digits>` ids, required files before done) live in `core/AGENTS.md`. Do not copy them here. A gate in this skill may only be stricter.

## Done when

Checkable conditions for a finished invocation.

## Stop and ask when

Decisions only the human can make. One question, then stop.

## Next

The command to suggest. Do not run it.

## Guidance

Short hints a model may not infer. Omit this section when the sections above are enough.
