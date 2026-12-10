#!/usr/bin/env bash
# Sync canonical core/ artifacts into derived agent mirrors.
# Edit sources under core/ only — then run: ./installer/sync-cursor.sh
#
# Refreshes .cursor/, .claude/, and .github/skills/. Prune removes only
# skill folders this sync previously marked with .devflow-managed.
# Unmarked folders are left in place.

set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
CORE_AGENTS="$REPO_ROOT/core/AGENTS.md"
CORE_SKILLS="$REPO_ROOT/core/skills"
MANAGED_MARKER=".devflow-managed"

resolve_context_dir() {
  if [[ -n "${DEVFLOW_CONTEXT_DIR:-}" ]]; then
    echo "$DEVFLOW_CONTEXT_DIR"
    return
  fi
  local manifest="$REPO_ROOT/devflow.context.yaml"
  if [[ -f "$manifest" ]]; then
    local value
    value="$(grep -E '^context_dir:' "$manifest" | head -1 | sed -E 's/^context_dir:[[:space:]]*//' | tr -d "\"'")"
    if [[ -n "$value" ]]; then
      echo "$value"
      return
    fi
  fi
  echo "artifacts"
}

expand_context_paths() {
  local content="$1"
  local context_dir="$2"
  content="${content//\{context_dir\}\//$context_dir/}"
  echo "${content//@\{context_dir\}\//@$context_dir/}"
}

sync_mirror() {
  local agents_dest="$1"
  local skills_dest="$2"
  local context_dir="$3"

  if [[ -n "$agents_dest" ]]; then
    mkdir -p "$(dirname "$agents_dest")"
    expand_context_paths "$(cat "$CORE_AGENTS")" "$context_dir" > "$agents_dest"
    echo "Synced core/AGENTS.md -> ${agents_dest#"$REPO_ROOT"/} (context_dir: $context_dir)"
  fi

  mkdir -p "$skills_dest"
  local keep_file
  keep_file="$(mktemp)"

  local skill_dir skill_md name dest_dir
  for skill_dir in "$CORE_SKILLS"/*/; do
    [[ -d "$skill_dir" ]] || continue
    skill_md="${skill_dir}SKILL.md"
    [[ -f "$skill_md" ]] || continue
    name="$(basename "${skill_dir%/}")"
    dest_dir="$skills_dest/$name"
    rm -rf "$dest_dir"
    cp -R "$skill_dir" "$dest_dir"
    expand_context_paths "$(cat "$skill_md")" "$context_dir" > "$dest_dir/SKILL.md"
    printf 'devflow\n' > "$dest_dir/$MANAGED_MARKER"
    printf '%s\n' "$name" >> "$keep_file"
    echo "Synced skill: $name -> ${skills_dest#"$REPO_ROOT"/}"
  done

  local existing
  for existing in "$skills_dest"/*/; do
    [[ -d "$existing" ]] || continue
    name="$(basename "${existing%/}")"
    if grep -qxF "$name" "$keep_file"; then
      continue
    fi
    if [[ -f "$existing/$MANAGED_MARKER" ]]; then
      rm -rf "$existing"
      echo "Removed stale skill: $name"
    else
      echo "Left user skill unchanged: $name"
    fi
  done

  while IFS= read -r name; do
    [[ -n "$name" ]] || continue
    local nested="$skills_dest/$name/$name"
    if [[ -d "$nested" ]]; then
      rm -rf "$nested"
      echo "Removed nested duplicate: $nested"
    fi
  done < "$keep_file"

  rm -f "$keep_file"
}

CONTEXT_DIR="$(resolve_context_dir)"

[[ -f "$CORE_AGENTS" ]] || { echo "Missing $CORE_AGENTS" >&2; exit 1; }
[[ -d "$CORE_SKILLS" ]] || { echo "Missing $CORE_SKILLS" >&2; exit 1; }

# One SPEC / state / manifest template. The setup skill ships a copy because
# plugin installs do not include core/templates/.
setup_dir="$CORE_SKILLS/devflow-setup"
if [[ -d "$setup_dir" ]]; then
  mkdir -p "$setup_dir/references"
  cp "$REPO_ROOT/core/templates/SPEC.template.md" \
    "$setup_dir/references/SPEC.template.md"
  cp "$REPO_ROOT/core/templates/PROJECT_STATE.template.md" \
    "$setup_dir/references/PROJECT_STATE.template.md"
  cp "$REPO_ROOT/core/templates/devflow.context.template.yaml" \
    "$setup_dir/references/devflow.context.template.yaml"
  echo "Synced core/templates -> devflow-setup/references"
fi

sync_mirror "$REPO_ROOT/.cursor/AGENTS.md" "$REPO_ROOT/.cursor/skills" "$CONTEXT_DIR"
sync_mirror "$REPO_ROOT/.claude/AGENTS.md" "$REPO_ROOT/.claude/skills" "$CONTEXT_DIR"
sync_mirror "" "$REPO_ROOT/.github/skills" "$CONTEXT_DIR"

echo "Done. Canonical sources: core/"
