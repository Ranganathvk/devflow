from __future__ import annotations

import ast
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Every file that declares the devflow release version.
VERSION_SOURCES = (
    "pyproject.toml",
    "devflow_ai/__init__.py",
    "core/.cursor-plugin/plugin.json",
    "core/.claude-plugin/plugin.json",
    "uv.lock",
)


def _pyproject_version(path: Path) -> str:
    try:
        import tomllib
    except ModuleNotFoundError:  # Python 3.10
        match = re.search(r'^version\s*=\s*"([^"]+)"', path.read_text(encoding="utf-8"), re.M)
        if not match:
            raise ValueError(f"{path} has no version")
        return match.group(1)
    return tomllib.loads(path.read_text(encoding="utf-8"))["project"]["version"]


def _init_version(path: Path) -> str:
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "__version__" for t in node.targets
        ):
            return ast.literal_eval(node.value)
    raise ValueError(f"{path} has no __version__")


def _lock_version(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(
        r'\[\[package\]\]\nname = "devflow-ai"\nversion = "([^"]+)"', text
    )
    if not match:
        raise ValueError(f"{path} has no devflow-ai package entry")
    return match.group(1)


def read_versions(root: Path = ROOT) -> dict[str, str]:
    versions: dict[str, str] = {}
    for rel in VERSION_SOURCES:
        path = root / rel
        if rel == "pyproject.toml":
            versions[rel] = _pyproject_version(path)
        elif rel.endswith("__init__.py"):
            versions[rel] = _init_version(path)
        elif rel.endswith("plugin.json"):
            versions[rel] = json.loads(path.read_text(encoding="utf-8"))["version"]
        elif rel == "uv.lock":
            versions[rel] = _lock_version(path)
    return versions


def check(tag: str | None = None, root: Path = ROOT) -> list[str]:
    """Return problems; empty means every version source agrees (and matches tag)."""
    versions = read_versions(root)
    problems: list[str] = []
    distinct = set(versions.values())
    if len(distinct) != 1:
        problems.append(
            "version mismatch: " + ", ".join(f"{k}={v}" for k, v in versions.items())
        )
    if tag is not None:
        if tag.startswith("v"):
            problems.append(f"release tag {tag!r} must not start with 'v' (use e.g. 2.0.0)")
        for rel, value in versions.items():
            if value != tag:
                problems.append(f"release tag {tag!r} does not match {rel} version {value!r}")
    return problems


class VersionConsistencyTests(unittest.TestCase):
    def test_all_version_sources_agree(self):
        versions = read_versions()
        self.assertEqual(set(VERSION_SOURCES), set(versions))
        self.assertEqual(
            [], check(), "\n".join(f"{k}: {v}" for k, v in versions.items())
        )

    def test_release_tag_must_match_and_have_no_v_prefix(self):
        current = read_versions()["pyproject.toml"]
        self.assertEqual([], check(tag=current))
        self.assertTrue(check(tag="v" + current))
        self.assertTrue(check(tag="0.0.0-not-a-release"))


def main(argv: list[str]) -> int:
    tag = argv[1] if len(argv) > 1 and argv[1] else None
    problems = check(tag=tag)
    versions = read_versions()
    for rel, value in versions.items():
        print(f"{rel}: {value}")
    if tag is not None:
        print(f"release tag: {tag}")
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        return 1
    print(f"OK: all versions are {versions['pyproject.toml']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
