"""Per-skill token estimates.

Counts characters in each canonical ``SKILL.md`` and divides by 4, matching
the estimate used when the skills were slimmed. ``--base`` diffs that count
against another git ref.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path


def estimate_tokens(text: str) -> int:
    """Return ``len(text) // 4``.

    The divisor is characters, not UTF-8 bytes. A short file can estimate 0.
    """
    return len(text) // 4


@dataclass(frozen=True)
class SkillTokens:
    name: str
    chars: int
    tokens: int
    base_tokens: int | None = None

    @property
    def delta(self) -> int | None:
        if self.base_tokens is None:
            return None
        return self.tokens - self.base_tokens


def skill_dir(root: Path) -> Path:
    canonical = root / "core" / "skills"
    if canonical.is_dir():
        return canonical
    cursor = root / ".cursor" / "skills"
    if cursor.is_dir():
        return cursor
    raise FileNotFoundError(f"No core/skills or .cursor/skills under {root}")


def load_skill_texts(root: Path) -> dict[str, str]:
    found: dict[str, str] = {}
    for path in sorted(skill_dir(root).glob("*/SKILL.md")):
        found[path.parent.name] = path.read_text(encoding="utf-8")
    if not found:
        raise FileNotFoundError(f"No SKILL.md files under {skill_dir(root)}")
    return found


def _git_show(root: Path, ref: str, relative: str) -> str | None:
    completed = subprocess.run(
        ["git", "show", f"{ref}:{relative}"],
        cwd=root,
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        return None
    return completed.stdout.decode("utf-8", errors="replace")


def skill_token_rows(root: Path, base: str | None = None) -> list[SkillTokens]:
    """Estimate tokens for every skill. Missing skills at ``base`` count as 0."""
    root = root.resolve()
    current = load_skill_texts(root)
    rows: list[SkillTokens] = []
    for name, text in current.items():
        base_tokens: int | None = None
        if base is not None:
            relative = f"core/skills/{name}/SKILL.md"
            previous = _git_show(root, base, relative)
            base_tokens = 0 if previous is None else estimate_tokens(previous)
        rows.append(
            SkillTokens(
                name=name,
                chars=len(text),
                tokens=estimate_tokens(text),
                base_tokens=base_tokens,
            )
        )
    return rows


def format_token_report(rows: list[SkillTokens]) -> str:
    show_base = any(row.base_tokens is not None for row in rows)
    name_width = max([len("skill"), *[len(row.name) for row in rows]])
    lines = []
    if show_base:
        lines.append(
            f"{'skill':<{name_width}}  {'chars':>7}  {'tokens':>7}  {'base':>7}  {'delta':>7}"
        )
    else:
        lines.append(f"{'skill':<{name_width}}  {'chars':>7}  {'tokens':>7}")
    total_chars = 0
    total_tokens = 0
    total_base = 0
    for row in rows:
        total_chars += row.chars
        total_tokens += row.tokens
        if show_base:
            base_tokens = row.base_tokens or 0
            total_base += base_tokens
            delta = row.delta or 0
            sign = f"{delta:+d}"
            lines.append(
                f"{row.name:<{name_width}}  {row.chars:7d}  {row.tokens:7d}  {base_tokens:7d}  {sign:>7}"
            )
        else:
            lines.append(f"{row.name:<{name_width}}  {row.chars:7d}  {row.tokens:7d}")
    if show_base:
        delta = total_tokens - total_base
        lines.append(
            f"{'TOTAL':<{name_width}}  {total_chars:7d}  {total_tokens:7d}  {total_base:7d}  {delta:+7d}"
        )
    else:
        lines.append(f"{'TOTAL':<{name_width}}  {total_chars:7d}  {total_tokens:7d}")
    lines.append("tokens = characters // 4")
    return "\n".join(lines)
