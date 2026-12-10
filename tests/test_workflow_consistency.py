from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ADAPTER_SKILL_DIRS = (".cursor/skills", ".claude/skills", ".github/skills")
AGENT_MIRRORS = (".cursor/AGENTS.md", ".claude/AGENTS.md")


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys instead of silently accepting the last value."""


def _construct_mapping(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise yaml.constructor.ConstructorError(
                "while constructing a mapping", node.start_mark,
                f"duplicate key {key!r}", key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_mapping)


def resolve_context_dir(root=ROOT):
    override = os.environ.get("DEVFLOW_CONTEXT_DIR", "").strip()
    if override:
        return override
    manifest = root / "devflow.context.yaml"
    if manifest.is_file():
        for line in manifest.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and line.startswith("context_dir:"):
                value = line.split(":", 1)[1].strip().strip("\"'")
                if value:
                    return value
    return "artifacts"


def materialize(text, context_dir):
    text = text.replace("@{context_dir}/", f"@{context_dir}/")
    return text.replace("{context_dir}/", f"{context_dir}/")


def canonical_skills():
    return {p.parent.name: p for p in sorted((ROOT / "core/skills").glob("*/SKILL.md"))}


class WorkflowConsistencyTests(unittest.TestCase):
    def test_agent_harness_mirrors_match_canonical(self):
        expected = materialize((ROOT / "core/AGENTS.md").read_text(encoding="utf-8"), resolve_context_dir())
        for relative in AGENT_MIRRORS:
            with self.subTest(mirror=relative):
                self.assertEqual(expected, (ROOT / relative).read_text(encoding="utf-8"),
                                 f"{relative} drifted; regenerate from core/AGENTS.md")

    def test_skill_mirrors_match_canonical_and_have_no_stale_skills(self):
        canonical = canonical_skills()
        self.assertTrue(canonical, "No canonical skills found")
        expected_names = set(canonical)
        context_dir = resolve_context_dir()
        for adapter in ADAPTER_SKILL_DIRS:
            root = ROOT / adapter
            self.assertTrue(root.is_dir(), f"Missing {adapter}")
            actual_names = {p.parent.name for p in root.glob("*/SKILL.md")}
            self.assertEqual(expected_names, actual_names, f"{adapter} has missing/stale skills")
            for name, source in canonical.items():
                with self.subTest(adapter=adapter, skill=name):
                    expected = materialize(source.read_text(encoding="utf-8"), context_dir)
                    actual = (root / name / "SKILL.md").read_text(encoding="utf-8")
                    self.assertEqual(expected, actual, f"{adapter}/{name}/SKILL.md drifted")

    def test_skill_frontmatter_names_match_directories(self):
        for name, path in canonical_skills().items():
            with self.subTest(skill=name):
                text = path.read_text(encoding="utf-8")
                front = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
                self.assertIsNotNone(front, f"{path} missing YAML frontmatter")
                found = re.search(r"^name:\s*([a-z0-9-]+)\s*$", front.group(1), re.MULTILINE)
                self.assertIsNotNone(found, f"{path} missing simple name field")
                self.assertEqual(name, found.group(1))

    def test_contract_examples_parse_and_have_consistent_metadata(self):
        paths = sorted((ROOT / "core/contracts").glob("*.contract.yaml"))
        self.assertTrue(paths, "No canonical contract examples found")
        for path in paths:
            with self.subTest(contract=path.name):
                data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
                self.assertIsInstance(data, dict)
                for key in ("contract_version", "artifact", "workflow_profile"):
                    self.assertIn(key, data, f"{path} missing {key}")
                    self.assertIsInstance(data[key], str)
                self.assertEqual("1", data["contract_version"])
                self.assertEqual("devflow", data["workflow_profile"])
                self.assertEqual(path.name.removesuffix(".contract.yaml"), data["artifact"])

    def test_design_and_tasksplit_keep_explicit_approval_gate(self):
        design = (ROOT / "core/skills/design/SKILL.md").read_text(encoding="utf-8")
        tasksplit = (ROOT / "core/skills/tasksplit/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Set `design_status: approved` only after explicit human approval", design)
        self.assertIn("design_status: approved", tasksplit)
        self.assertIn("Do not invoke before design approval", tasksplit)
        self.assertIn("Stop for explicit human approval", tasksplit)

    def test_deprecated_aliases_only_run_their_remaining_step(self):
        tdd = (ROOT / "core/skills/tdd/SKILL.md").read_text(encoding="utf-8")
        learn = (ROOT / "core/skills/learn/SKILL.md").read_text(encoding="utf-8")
        change = (ROOT / "core/skills/change/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Deprecated", tdd)
        self.assertIn("Do not invoke before design approval", tdd)
        self.assertIn("Do not write `{context_dir}/<FEATURE>_TASKS.contract.yaml`", tdd)
        self.assertIn("Deprecated", learn)
        self.assertIn("Do not write `{context_dir}/<FEATURE>_C<n>_LEARN.contract.yaml`", learn)
        self.assertIn("Set `design_status: approved` only after explicit human approval", change)
        self.assertIn("The proposal itself is not approval", change)

    def test_each_contract_artifact_has_one_owning_skill(self):
        """Creators of a contract are the non-deprecated skills that write it.

        /change writes the same feature contract as /design for the lite lane.
        /implement updates task status on the queue /tasksplit creates.
        Deprecated aliases are excluded so /tdd and /learn are not second owners.
        """
        expected = {
            "SYSTEM_HLD.contract.yaml": {"system-hld"},
            "FEATURE_SLICES.contract.yaml": {"slice"},
            "FEATURE_PLAN.contract.yaml": {"understand"},
            "FEATURE.contract.yaml": {"design", "change"},
            "FEATURE_DB.contract.yaml": {"design"},
            "FEATURE_API.contract.yaml": {"design"},
            "FEATURE_TDD.contract.yaml": {"tasksplit"},
            "FEATURE_TASKS.contract.yaml": {"tasksplit", "implement"},
            "FEATURE_C_REVIEW.contract.yaml": {"review"},
            "SECURITY_REVIEW.contract.yaml": {"security-review"},
        }
        actual = {}
        for name, path in canonical_skills().items():
            text = path.read_text(encoding="utf-8")
            if _is_deprecated_alias(text):
                continue
            for artifact in _written_contract_artifacts(text):
                actual.setdefault(artifact, set()).add(name)
        self.assertEqual(expected, actual)

    def test_feature_plan_example_matches_understand_contract(self):
        path = ROOT / "core/contracts/feature_plan.contract.yaml"
        text = path.read_text(encoding="utf-8")
        data = yaml.load(text, Loader=UniqueKeyLoader)
        for banned in (
            "plan_status",
            "current_stage",
            "current_task",
            "understand_contract_path",
            "stages",
            "awaiting_approval",
        ):
            self.assertNotIn(banned, data)
        self.assertEqual("feature_plan", data["artifact"])
        self.assertIn("approval", data)
        self.assertIn("ready_for_design", data)
        skill = (ROOT / "core/skills/understand/SKILL.md").read_text(encoding="utf-8")
        extra = _yaml_key_paths(text) - _written_contract_fields(skill)
        self.assertEqual(set(), extra, "plan example has keys /understand does not write")

    def test_feature_tasks_example_matches_tasksplit_contract(self):
        path = ROOT / "core/contracts/feature_tasks.contract.yaml"
        text = path.read_text(encoding="utf-8")
        skill = (ROOT / "core/skills/tasksplit/SKILL.md").read_text(encoding="utf-8")
        extra = _yaml_key_paths(text) - _written_contract_fields(skill)
        self.assertEqual(set(), extra, "tasks example has keys /tasksplit does not write")
        self.assertNotIn("delivery_profile", text)

    def test_delivery_profile_is_not_part_of_the_feature_contract(self):
        for path in (ROOT / "core/skills").glob("*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                self.assertNotIn("delivery_profile", path.read_text(encoding="utf-8"))

    def test_review_does_not_treat_the_understand_plan_as_a_task_queue(self):
        text = (ROOT / "core/skills/review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn(
            "Never look for `current_task` on `<FEATURE>_PLAN.contract.yaml`",
            text,
        )
        self.assertNotIn("plan_contract_path", text)
        self.assertIn("tasks_contract_path", text)
        self.assertNotIn("*_PLAN.contract.yaml", text)

    def test_design_and_implement_read_learnings(self):
        agents = (ROOT / "core/AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("{context_dir}/LEARNINGS.md", agents)
        for name in ("design", "implement", "change"):
            text = (ROOT / "core/skills" / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertIn("{context_dir}/LEARNINGS.md", text)

    def test_setup_skill_templates_match_canonical(self):
        pairs = (
            ("core/templates/SPEC.template.md", "core/skills/devflow-setup/references/SPEC.template.md"),
            ("core/templates/PROJECT_STATE.template.md", "core/skills/devflow-setup/references/PROJECT_STATE.template.md"),
            (
                "core/templates/devflow.context.template.yaml",
                "core/skills/devflow-setup/references/devflow.context.template.yaml",
            ),
        )
        for source, copy in pairs:
            with self.subTest(template=source):
                self.assertEqual(
                    (ROOT / source).read_text(encoding="utf-8"),
                    (ROOT / copy).read_text(encoding="utf-8"),
                    f"{copy} drifted from {source}",
                )

    def test_repo_sync_prunes_managed_skills_and_keeps_user_skills(self):
        import tempfile

        from devflow_ai.installer import sync_artifacts

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "framework" / "core" / "skills" / "change"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: change\ndescription: test\n---\n# /change\n",
                encoding="utf-8",
            )
            agents = root / "framework" / "core" / "AGENTS.md"
            agents.write_text("# harness\n", encoding="utf-8")
            dest = root / "repo" / ".cursor" / "skills"
            user = dest / "my-notes"
            user.mkdir(parents=True)
            (user / "SKILL.md").write_text("# user\n", encoding="utf-8")
            stale = dest / "old-devflow"
            stale.mkdir()
            (stale / "SKILL.md").write_text("# old\n", encoding="utf-8")
            (stale / ".devflow-managed").write_text("devflow\n", encoding="utf-8")

            lines = sync_artifacts(
                root / "framework",
                skills_dest=dest,
                agents_dest=root / "repo" / ".cursor" / "AGENTS.md",
                prune_stale=True,
                context_dir="artifacts",
            )

            self.assertTrue((dest / "change" / "SKILL.md").is_file())
            self.assertTrue((dest / "change" / ".devflow-managed").is_file())
            self.assertEqual("# user\n", (user / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse(stale.exists())
            self.assertTrue(any("Left user skill unchanged: my-notes" in line for line in lines))
            self.assertTrue(any("Removed stale skill: old-devflow" in line for line in lines))

    def test_sync_script_keeps_unmarked_user_skills(self):
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skill = root / "core" / "skills" / "change"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text(
                "---\nname: change\ndescription: test\n---\n`{context_dir}/SPEC.md`\n",
                encoding="utf-8",
            )
            (root / "core" / "AGENTS.md").write_text("# harness {context_dir}/SPEC.md\n", encoding="utf-8")
            user = root / ".cursor" / "skills" / "my-notes"
            user.mkdir(parents=True)
            (user / "SKILL.md").write_text("# user\n", encoding="utf-8")
            stale = root / ".github" / "skills" / "old-devflow"
            stale.mkdir(parents=True)
            (stale / "SKILL.md").write_text("# old\n", encoding="utf-8")
            (stale / ".devflow-managed").write_text("devflow\n", encoding="utf-8")

            completed = subprocess.run(
                ["bash", str(ROOT / "installer" / "sync-cursor.sh")],
                cwd=root,
                env={**os.environ, "REPO_ROOT": str(root)},
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr + completed.stdout)
            mirrored = (root / ".cursor" / "skills" / "change" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("artifacts/SPEC.md", mirrored)
            self.assertNotIn("{context_dir}/", mirrored)
            self.assertTrue((root / ".claude" / "skills" / "change" / ".devflow-managed").is_file())
            self.assertTrue((root / ".github" / "skills" / "change" / "SKILL.md").is_file())
            self.assertEqual("# user\n", (user / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse(stale.exists())
            self.assertIn("Left user skill unchanged: my-notes", completed.stdout)
            self.assertIn("Removed stale skill: old-devflow", completed.stdout)

    def test_design_markdown_is_optional_and_harness_has_no_rollup_contract(self):
        design = (ROOT / "core/skills/design/SKILL.md").read_text(encoding="utf-8")
        agents = (ROOT / "core/AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("Optional when separate human review adds value or is requested", design)
        self.assertIn("optional design review", agents.lower())
        self.assertNotIn("UNDERSTAND.contract.yaml", agents)

    def test_implement_stays_bounded_to_one_unit(self):
        text = (ROOT / "core/skills/implement/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Implement **one** bounded chunk", text)
        self.assertIn("One invocation = one task **or** one lite feature", text)
        self.assertIn("Multiple tasks/features in one run", text)

    def test_task_queue_requires_human_approval(self):
        text = (ROOT / "core/skills/tasksplit/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Stop for explicit human approval", text)
        self.assertIn("tasks_status: approved", text)

    def test_skill_contract_reads_are_written(self):
        """Fail when a skill reads a contract artifact or dotted field no skill writes.

        Catches handoff drift such as a required ``UNDERSTAND.contract.yaml`` after
        ``/understand`` stopped emitting it, or a gate on ``design_stages.compat.blocking``
        after ``/design`` dropped that stage machine.
        """
        written_artifacts, written_fields = set(), set()
        read_artifacts, read_fields = {}, {}
        for name, path in canonical_skills().items():
            text = path.read_text(encoding="utf-8")
            written_artifacts |= _written_contract_artifacts(text)
            written_fields |= _written_contract_fields(text)
            for artifact in _read_contract_artifacts(text):
                read_artifacts.setdefault(artifact, set()).add(name)
            for field in _read_contract_fields(text):
                read_fields.setdefault(field, set()).add(name)
        for path in sorted((ROOT / "core/contracts").glob("*.contract.yaml")):
            written_fields |= _yaml_key_paths(path.read_text(encoding="utf-8"))

        missing = {
            "artifacts": {
                artifact: sorted(skills)
                for artifact, skills in sorted(read_artifacts.items())
                if artifact not in written_artifacts
            },
            "fields": {
                field: sorted(skills)
                for field, skills in sorted(read_fields.items())
                if field not in written_fields
            },
        }
        self.assertEqual(
            {"artifacts": {}, "fields": {}},
            missing,
            "contract artifacts or fields read by a skill are never written",
        )


_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
_HEADING_RE = re.compile(r"^##\s+(.+)$", re.MULTILINE)
_BACKTICK_RE = re.compile(r"`([^`]+)`")
_WRITE_LINE_RE = re.compile(r"(?i)\b(write|writes|persist|persists|append|appended|created or replaced)\b")
_READ_LINE_RE = re.compile(r"(?i)\b(requires?|required|read|load|resume|gates?)\b")
_NEGATIVE_LINE_RE = re.compile(
    r"(?i)(?:\b(?:do not|don't|never)\b|\bnot\b).{0,48}\b(?:create|write|emit|require|look)\b"
)
_FIELD_RE = re.compile(r"^[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]+)+$")
_FILE_EXT_RE = re.compile(r"\.(?:yaml|yml|md|py|json|toml|txt|sh|ps1)$", re.IGNORECASE)
_YAML_KEY_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")


def _is_deprecated_alias(text):
    front = re.match(r"\A---\n(.*?)\n---(?:\n|$)", text, re.DOTALL)
    return bool(front and re.search(r"(?i)\bdeprecated\b", front.group(1)))


def _skill_prose(text):
    text = _FRONTMATTER_RE.sub("", text, count=1)
    return _FENCE_RE.sub("", text)


def _sections(text):
    matches = list(_HEADING_RE.finditer(text))
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        yield match.group(1).strip().lower(), text[start:end]


def _normalize_contract(token):
    token = token.strip().strip(".,;:")
    for prefix in ("{context_dir}/", "<context_dir>/"):
        token = token.replace(prefix, "")
    if "/" in token or "\\" in token or not token.endswith(".contract.yaml"):
        return None
    token = token.replace("<FEATURE>", "FEATURE").replace("<feature>", "FEATURE")
    token = token.replace("*", "FEATURE")
    token = re.sub(r"<[^>]+>", "", token)
    return token


def _contracts_on_line(line):
    found = []
    for token in _BACKTICK_RE.findall(line):
        normalized = _normalize_contract(token)
        if normalized:
            found.append(normalized)
    return found


def _read_contract_artifacts(text):
    prose = _skill_prose(text)
    found = set()
    for title, body in _sections(prose):
        is_input = title.startswith("input")
        for line in body.splitlines():
            if _NEGATIVE_LINE_RE.search(line):
                continue
            if is_input or _READ_LINE_RE.search(line):
                found.update(_contracts_on_line(line))
    return found


def _written_contract_artifacts(text):
    prose = _skill_prose(text)
    found = set()
    for title, body in _sections(prose):
        is_output = "output" in title or title.startswith("durable")
        for line in body.splitlines():
            if _NEGATIVE_LINE_RE.search(line):
                continue
            if is_output or _WRITE_LINE_RE.search(line):
                found.update(_contracts_on_line(line))
    return found


def _read_contract_fields(text):
    found = set()
    for token in _BACKTICK_RE.findall(_skill_prose(text)):
        token = token.strip()
        if _FILE_EXT_RE.search(token) or "/" in token or "*" in token or " " in token:
            continue
        if _FIELD_RE.fullmatch(token):
            found.add(token)
    return found


def _yaml_key_paths(yaml_text):
    paths = set()
    stack = []
    for line in yaml_text.splitlines():
        code = line.split("#", 1)[0].rstrip()
        if not code.strip():
            continue
        indent = len(code) - len(code.lstrip(" "))
        stripped = code.strip()
        if stripped.startswith("- "):
            rest = stripped[2:].strip()
            if ":" not in rest:
                continue
            key = rest.split(":", 1)[0].strip()
            key_indent = indent + 2
        elif ":" in stripped:
            key = stripped.split(":", 1)[0].strip()
            key_indent = indent
        else:
            continue
        if not _YAML_KEY_RE.fullmatch(key or ""):
            continue
        while stack and stack[-1][0] >= key_indent:
            stack.pop()
        paths.add(".".join([item[1] for item in stack] + [key]))
        stack.append((key_indent, key))
    return paths


def _written_contract_fields(text):
    text = _FRONTMATTER_RE.sub("", text, count=1)
    found = set()
    for block in re.findall(r"```yaml\n(.*?)```", text, flags=re.DOTALL):
        found |= _yaml_key_paths(block)
    return found


if __name__ == "__main__":
    unittest.main()
