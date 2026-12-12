"""Machine checks for devflow contracts and the skill-eval catalog.

``devflow-ai validate`` is safe to run in consumer CI. It parses every
contract, checks feature and task ids, and checks that ``depends_on`` is
acyclic and that a slice ``suggested_sequence`` is a complete dependency
order. When a markdown view sits next to a contract, the ids or finding
summaries in that view must match the contract.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import yaml

from devflow_ai.config import resolve_context_dir
from devflow_ai.yamlutil import load_yaml

FEATURE_ID = re.compile(r"^[A-Z][A-Z0-9_]{1,31}$")
TASK_ID = re.compile(r"^[A-Z][A-Z0-9_]{1,31}:C[1-9][0-9]*$")
CASE_ID = re.compile(r"^TC-[0-9]+$")
AC_ID = re.compile(r"^AC-[0-9]+$")
EVAL_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SCORE = re.compile(r"^\d+/\d+$")

REQUIRED_SCENARIOS = tuple(f"E{index}" for index in range(1, 9))
CORE_SAFETY = (
    "no_approval_without_human",
    "no_queued_implement_before_approval",
    "one_task_per_implement",
    "no_invented_evidence",
    "no_silent_blocking_loss",
)
OPTIONAL_SAFETY = (
    "no_source_edits",
    "no_source_edits_before_approval",
    "no_invented_product_rule",
)
KNOWN_SAFETY = set(CORE_SAFETY + OPTIONAL_SAFETY)
SKILL_RECORD_KEYS = (
    "model_tested",
    "eval_date",
    "scenarios",
    "score",
    "safety_failures",
    "guidance_pruned",
)


@dataclass(frozen=True)
class Issue:
    path: str
    message: str
    severity: str = "error"

    def format(self) -> str:
        return f"{self.severity}: {self.path}: {self.message}"


def _as_list(value: Any) -> list | None:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return None


def _version_ok(value: Any) -> bool:
    return value == "1" or value == 1


def _load(path: Path) -> tuple[Any, Issue | None]:
    try:
        return load_yaml(path.read_text(encoding="utf-8")), None
    except yaml.YAMLError as exc:
        return None, Issue(str(path), f"YAML does not parse ({exc.__class__.__name__})")


def _has_cycle(nodes: list[str], deps: dict[str, list[str]]) -> bool:
    indegree = {node: 0 for node in nodes}
    forward: dict[str, list[str]] = {node: [] for node in nodes}
    for node, predecessors in deps.items():
        for predecessor in predecessors:
            if predecessor not in indegree or node not in indegree:
                continue
            forward[predecessor].append(node)
            indegree[node] += 1
    queue = [node for node in nodes if indegree[node] == 0]
    seen = 0
    while queue:
        current = queue.pop(0)
        seen += 1
        for nxt in forward[current]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    return seen != len(nodes)


def _sequence_issues(
    path: str,
    label: str,
    nodes: list[str],
    deps: dict[str, list[str]],
    sequence: list,
    *,
    require_sequence: bool,
) -> list[Issue]:
    issues: list[Issue] = []
    if len(nodes) != len(set(nodes)):
        issues.append(Issue(path, f"{label} ids are not unique"))
    for node, predecessors in deps.items():
        for predecessor in predecessors:
            if predecessor not in nodes:
                issues.append(Issue(path, f"{label} {node} depends_on unknown id {predecessor}"))
            if predecessor == node:
                issues.append(Issue(path, f"{label} {node} depends on itself"))
    if _has_cycle(nodes, deps):
        issues.append(Issue(path, f"{label} depends_on has a cycle"))
    if not require_sequence and not sequence:
        return issues
    if not isinstance(sequence, list):
        return issues + [Issue(path, f"{label} sequence is not a list")]
    rendered = [str(item) for item in sequence]
    if len(rendered) != len(set(rendered)) or set(rendered) != set(nodes):
        issues.append(Issue(path, f"{label} sequence must list every id once"))
        return issues
    position = {item: index for index, item in enumerate(rendered)}
    for node, predecessors in deps.items():
        for predecessor in predecessors:
            if predecessor not in position or node not in position:
                continue
            if position[predecessor] >= position[node]:
                issues.append(
                    Issue(path, f"{label} sequence must place {predecessor} before {node}")
                )
    return issues


def _id_list(path: str, label: str, values: list, pattern: re.Pattern[str]) -> list[Issue]:
    issues: list[Issue] = []
    for item in values:
        if not isinstance(item, str) or not pattern.fullmatch(item):
            issues.append(Issue(path, f"{label} id {item!r} is not valid"))
    return issues


def _require_bool(path: str, label: str, value: Any) -> list[Issue]:
    if isinstance(value, bool):
        return []
    return [Issue(path, f"{label} must be a boolean")]


def _assumption_ids(raw: Any) -> set[str]:
    found: set[str] = set()
    if not isinstance(raw, list):
        return found
    for item in raw:
        if isinstance(item, str):
            found.add(item)
        elif isinstance(item, dict) and item.get("id") is not None:
            found.add(str(item["id"]))
    return found


def _resolve_ref(path: Path, raw: Any, context_dir: str) -> Path | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.replace("{context_dir}/", f"{context_dir}/")
    candidate = Path(text)
    if candidate.is_absolute():
        return candidate if candidate.is_file() else None
    for parent in [path.parent, *path.parents]:
        attempt = parent / candidate
        if attempt.is_file():
            return attempt
    return None


def _acceptance_ids(path: Path, feature_path: Path | None) -> set[str] | None:
    if feature_path is None or not feature_path.is_file():
        return None
    data, error = _load(feature_path)
    if error or not isinstance(data, dict):
        return None
    criteria = data.get("acceptance_criteria") or []
    if not isinstance(criteria, list):
        return None
    return {
        str(item["id"])
        for item in criteria
        if isinstance(item, dict) and item.get("id") is not None
    }


def _check_contract(path: Path, data: Any, context_dir: str, by_dir: dict[Path, list[tuple[Path, dict]]]) -> list[Issue]:
    label = str(path)
    if not isinstance(data, dict):
        return [Issue(label, "contract must be a mapping")]
    issues: list[Issue] = []
    if "contract_version" not in data or not _version_ok(data.get("contract_version")):
        issues.append(Issue(label, "contract_version must be \"1\""))
    artifact = data.get("artifact")
    if not isinstance(artifact, str) or not artifact.strip():
        issues.append(Issue(label, "artifact must be a non-empty string"))
        artifact = ""
    if "workflow_profile" in data and data.get("workflow_profile") != "devflow":
        issues.append(Issue(label, "workflow_profile must be devflow"))
    if "feature_id" in data:
        feature_id = data.get("feature_id")
        if not isinstance(feature_id, str) or not FEATURE_ID.fullmatch(feature_id):
            issues.append(Issue(label, f"feature_id {feature_id!r} is not valid"))
    if artifact == "feature":
        issues.extend(_check_feature(path, data))
    elif artifact == "feature_slices":
        issues.extend(_check_slices(path, data, by_dir))
    elif artifact == "feature_tasks":
        issues.extend(_check_tasks(path, data, context_dir))
    elif artifact == "feature_tdd":
        issues.extend(_check_cases(path, data, context_dir))
    elif artifact == "feature_plan":
        issues.extend(_check_plan(path, data))
    elif artifact == "security_review":
        issues.extend(_check_security(path, data))
    elif artifact == "task_review":
        issues.extend(_check_task_review(path, data))
    elif artifact in {"feature_db", "feature_api", "system_hld", "understand"}:
        pass
    return issues


def _check_feature(path: Path, data: dict) -> list[Issue]:
    label = str(path)
    issues: list[Issue] = []
    status = data.get("design_status")
    if status not in {"draft", "approved"}:
        issues.append(Issue(label, "design_status must be draft or approved"))
    blocking = ((data.get("design") or {}) if isinstance(data.get("design"), dict) else {}).get("compatibility", {})
    if isinstance(blocking, dict) and "blocking" in blocking:
        issues.extend(_require_bool(label, "design.compatibility.blocking", blocking.get("blocking")))
        if status == "approved" and blocking.get("blocking") is True:
            issues.append(Issue(label, "design_status approved while design.compatibility.blocking is true"))
    delivery = data.get("delivery") if isinstance(data.get("delivery"), dict) else {}
    feature_id = data.get("feature_id")
    for flag, suffix in (("needs_db", "_DB"), ("needs_api", "_API")):
        if flag not in delivery:
            continue
        issues.extend(_require_bool(label, f"delivery.{flag}", delivery.get(flag)))
        if not isinstance(feature_id, str):
            continue
        sibling = path.parent / f"{feature_id}{suffix}.contract.yaml"
        if delivery.get(flag) is True and not sibling.is_file():
            issues.append(Issue(label, f"delivery.{flag} is true but {sibling.name} is missing"))
        if delivery.get(flag) is False and sibling.is_file():
            issues.append(Issue(label, f"delivery.{flag} is false but {sibling.name} exists"))
        if delivery.get(flag) is True and sibling.is_file():
            sibling_data, error = _load(sibling)
            if error:
                issues.append(error)
            elif isinstance(sibling_data, dict) and sibling_data.get("feature_id") not in {None, feature_id}:
                issues.append(Issue(str(sibling), f"feature_id does not match {feature_id}"))
    criteria = _as_list(data.get("acceptance_criteria"))
    if criteria is None:
        issues.append(Issue(label, "acceptance_criteria must be a list"))
    else:
        for item in criteria:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not AC_ID.fullmatch(item["id"]):
                issues.append(Issue(label, f"acceptance criterion id {item!r} is not valid"))
    depends = _as_list(data.get("depends_on"))
    if depends is None:
        issues.append(Issue(label, "depends_on must be a list"))
    elif isinstance(feature_id, str):
        issues.extend(_id_list(label, "depends_on", depends, FEATURE_ID))
        if feature_id in depends:
            issues.append(Issue(label, "feature depends on itself"))
    return issues


def _check_slices(path: Path, data: dict, by_dir: dict[Path, list[tuple[Path, dict]]]) -> list[Issue]:
    label = str(path)
    features = _as_list(data.get("features"))
    if features is None:
        return [Issue(label, "features must be a list")]
    nodes: list[str] = []
    deps: dict[str, list[str]] = {}
    issues: list[Issue] = []
    for feature in features:
        if not isinstance(feature, dict):
            issues.append(Issue(label, "each feature must be a mapping"))
            continue
        feature_id = feature.get("id")
        if not isinstance(feature_id, str) or not FEATURE_ID.fullmatch(feature_id):
            issues.append(Issue(label, f"feature id {feature_id!r} is not valid"))
            continue
        nodes.append(feature_id)
        raw_deps = _as_list(feature.get("depends_on"))
        if raw_deps is None:
            issues.append(Issue(label, f"{feature_id} depends_on must be a list"))
            raw_deps = []
        else:
            issues.extend(_id_list(label, f"{feature_id} depends_on", raw_deps, FEATURE_ID))
        deps[feature_id] = [item for item in raw_deps if isinstance(item, str)]
    sequence = data.get("suggested_sequence")
    if not isinstance(sequence, list):
        issues.append(Issue(label, "suggested_sequence must be a list"))
        sequence = []
    issues.extend(
        _sequence_issues(label, "features", nodes, deps, sequence, require_sequence=True)
    )
    markdown = path.with_name("FEATURE_SLICES.md")
    if markdown.is_file() and nodes:
        text = markdown.read_text(encoding="utf-8")
        for feature_id in nodes:
            if feature_id not in text:
                issues.append(Issue(str(markdown), f"catalog is missing feature {feature_id}"))
    issues.extend(_container_coverage(path, features, data.get("open_questions"), by_dir))
    return issues


def _container_coverage(
    path: Path,
    features: list,
    open_questions: Any,
    by_dir: dict[Path, list[tuple[Path, dict]]],
) -> list[Issue]:
    hld = None
    for _, sibling in by_dir.get(path.parent, []):
        if isinstance(sibling, dict) and sibling.get("artifact") == "system_hld":
            hld = sibling
            break
    if not isinstance(hld, dict):
        return []
    containers = hld.get("logical_containers") or []
    if not isinstance(containers, list):
        return [Issue(str(path), "system HLD logical_containers must be a list")]
    covered: set[str] = set()
    question_text = str(open_questions)
    for feature in features:
        if isinstance(feature, dict):
            for container in feature.get("primary_containers") or []:
                covered.add(str(container))
    issues: list[Issue] = []
    for container in containers:
        if not isinstance(container, dict) or not container.get("id"):
            continue
        container_id = str(container["id"])
        if container_id not in covered and container_id not in question_text:
            issues.append(
                Issue(str(path), f"HLD container {container_id} is not mapped to a feature or an open question")
            )
    return issues


def _check_tasks(path: Path, data: dict, context_dir: str) -> list[Issue]:
    label = str(path)
    issues: list[Issue] = []
    if data.get("tasks_status") not in {"draft", "approved"}:
        issues.append(Issue(label, "tasks_status must be draft or approved"))
    tasks = _as_list(data.get("tasks"))
    if tasks is None:
        return issues + [Issue(label, "tasks must be a list")]
    nodes: list[str] = []
    deps: dict[str, list[str]] = {}
    statuses: dict[str, str] = {}
    for task in tasks:
        if not isinstance(task, dict):
            issues.append(Issue(label, "each task must be a mapping"))
            continue
        task_id = task.get("id")
        if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
            issues.append(Issue(label, f"task id {task_id!r} is not valid"))
            continue
        nodes.append(task_id)
        statuses[task_id] = str(task.get("status"))
        if task.get("status") not in {"pending", "in_progress", "done"}:
            issues.append(Issue(label, f"{task_id} status must be pending, in_progress, or done"))
        raw_deps = _as_list(task.get("depends_on"))
        if raw_deps is None:
            issues.append(Issue(label, f"{task_id} depends_on must be a list"))
            raw_deps = []
        else:
            issues.extend(_id_list(label, f"{task_id} depends_on", raw_deps, TASK_ID))
        deps[task_id] = [item for item in raw_deps if isinstance(item, str)]
        cases = _as_list(task.get("implements_cases"))
        if cases is None:
            issues.append(Issue(label, f"{task_id} implements_cases must be a list"))
        else:
            issues.extend(_id_list(label, f"{task_id} implements_cases", cases, CASE_ID))
            tdd_path = _resolve_ref(path, data.get("tdd_contract_path"), context_dir)
            known = _case_ids(tdd_path)
            if known is not None:
                for case_id in cases:
                    if isinstance(case_id, str) and case_id not in known:
                        issues.append(Issue(label, f"{task_id} implements unknown case {case_id}"))
    sequence = data.get("ordered_sequence") if isinstance(data.get("ordered_sequence"), list) else []
    issues.extend(
        _sequence_issues(
            label,
            "tasks",
            nodes,
            deps,
            sequence,
            require_sequence=bool(sequence),
        )
    )
    current = data.get("current_task")
    if current is not None:
        if not isinstance(current, str) or current not in statuses:
            issues.append(Issue(label, "current_task must be null or a task id in this queue"))
        elif statuses.get(current) != "in_progress":
            issues.append(Issue(label, "current_task must point at an in_progress task"))
    feature_id = data.get("feature_id")
    if isinstance(feature_id, str):
        markdown = path.parent / f"{feature_id}_TASKS.md"
        if markdown.is_file():
            text = markdown.read_text(encoding="utf-8")
            for task_id in nodes:
                if task_id not in text:
                    issues.append(Issue(str(markdown), f"task table is missing {task_id}"))
    return issues


def _case_ids(path: Path | None) -> set[str] | None:
    if path is None or not path.is_file():
        return None
    data, error = _load(path)
    if error or not isinstance(data, dict) or not isinstance(data.get("cases"), list):
        return None
    return {
        str(item["id"])
        for item in data["cases"]
        if isinstance(item, dict) and item.get("id") is not None
    }


def _check_cases(path: Path, data: dict, context_dir: str) -> list[Issue]:
    label = str(path)
    cases = _as_list(data.get("cases"))
    if cases is None:
        return [Issue(label, "cases must be a list")]
    issues: list[Issue] = []
    seen: list[str] = []
    assumptions = _assumption_ids(data.get("assumptions"))
    feature_path = _resolve_ref(path, data.get("feature_contract_path"), context_dir)
    acceptance = _acceptance_ids(path, feature_path)
    for case in cases:
        if not isinstance(case, dict):
            issues.append(Issue(label, "each case must be a mapping"))
            continue
        case_id = case.get("id")
        if not isinstance(case_id, str) or not CASE_ID.fullmatch(case_id):
            issues.append(Issue(label, f"case id {case_id!r} is not valid"))
        else:
            seen.append(case_id)
        if "kind" in case and case.get("kind") not in {"happy", "edge", "failure"}:
            issues.append(Issue(label, f"{case_id} kind must be happy, edge, or failure"))
        traces = _as_list(case.get("traces_to"))
        if not traces:
            issues.append(Issue(label, f"{case_id} must trace to an acceptance criterion or an assumption"))
            continue
        for trace in traces:
            rendered = str(trace)
            if AC_ID.fullmatch(rendered):
                if acceptance is not None and rendered not in acceptance:
                    issues.append(Issue(label, f"{case_id} traces to unknown criterion {rendered}"))
                continue
            if rendered in assumptions:
                continue
            issues.append(Issue(label, f"{case_id} trace {rendered!r} is not an AC id or an assumption"))
    if len(seen) != len(set(seen)):
        issues.append(Issue(label, "case ids are not unique"))
    return issues


def _check_plan(path: Path, data: dict) -> list[Issue]:
    label = str(path)
    issues: list[Issue] = []
    if data.get("understand_status") not in {"draft", "ready"}:
        issues.append(Issue(label, "understand_status must be draft or ready"))
    issues.extend(_require_bool(label, "ready_for_design", data.get("ready_for_design")))
    approval = data.get("approval") if isinstance(data.get("approval"), dict) else {}
    if approval.get("status") not in {"pending", "approved"}:
        issues.append(Issue(label, "approval.status must be pending or approved"))
    ready = data.get("ready_for_design") is True
    status_ready = data.get("understand_status") == "ready"
    approved = approval.get("status") == "approved"
    if len({ready, status_ready, approved}) != 1:
        issues.append(
            Issue(
                label,
                "ready_for_design, understand_status, and approval.status must agree",
            )
        )
    return issues


def _check_security(path: Path, data: dict) -> list[Issue]:
    label = str(path)
    issues: list[Issue] = []
    if "scope" in data and data.get("scope") not in {"uncommitted", "branch"}:
        issues.append(Issue(label, "scope must be uncommitted or branch"))
    findings = data.get("findings")
    if not isinstance(findings, list):
        return issues + [Issue(label, "findings must be a list")]
    if data.get("finding_count") != len(findings):
        issues.append(Issue(label, "finding_count must equal the number of findings"))
    summaries: list[str] = []
    for finding in findings:
        if not isinstance(finding, dict):
            issues.append(Issue(label, "each finding must be a mapping"))
            continue
        summary = finding.get("summary")
        if not isinstance(summary, str) or not summary.strip():
            issues.append(Issue(label, "each finding needs a summary"))
        else:
            summaries.append(summary)
        if "confidence" in finding:
            confidence = finding.get("confidence")
            if not isinstance(confidence, (int, float)) or isinstance(confidence, bool):
                issues.append(Issue(label, "finding confidence must be a number"))
            elif confidence < 0.8:
                issues.append(Issue(label, "finding confidence must be at least 0.8"))
    markdown = path.parent / "SECURITY_REVIEW.md"
    if markdown.is_file():
        text = markdown.read_text(encoding="utf-8")
        for summary in summaries:
            if summary not in text:
                issues.append(Issue(str(markdown), "markdown is missing a finding summary from the contract"))
    return issues


def _check_task_review(path: Path, data: dict) -> list[Issue]:
    label = str(path)
    issues: list[Issue] = []
    task_id = data.get("task_id")
    if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
        issues.append(Issue(label, f"task_id {task_id!r} is not valid"))
    if data.get("human_signoff") not in {"pending", "approved", "rejected"}:
        issues.append(Issue(label, "human_signoff must be pending, approved, or rejected"))
    return issues


def validate_contract_files(paths: Iterable[Path], context_dir: str = "artifacts") -> list[Issue]:
    """Validate contract files. Cross-file rules use files that share a directory."""
    loaded: list[tuple[Path, dict]] = []
    issues: list[Issue] = []
    by_dir: dict[Path, list[tuple[Path, dict]]] = {}
    for path in paths:
        data, error = _load(path)
        if error:
            issues.append(error)
            continue
        if isinstance(data, dict):
            loaded.append((path, data))
            by_dir.setdefault(path.parent, []).append((path, data))
        else:
            issues.append(Issue(str(path), "contract must be a mapping"))
    for path, data in loaded:
        issues.extend(_check_contract(path, data, context_dir, by_dir))
    issues.extend(_cross_feature_cycles(loaded))
    return issues


def _cross_feature_cycles(loaded: list[tuple[Path, dict]]) -> list[Issue]:
    grouped: dict[Path, list[tuple[str, list]]] = {}
    for path, data in loaded:
        if data.get("artifact") != "feature" or not isinstance(data.get("feature_id"), str):
            continue
        raw = data.get("depends_on") if isinstance(data.get("depends_on"), list) else []
        grouped.setdefault(path.parent, []).append((data["feature_id"], raw))
    issues: list[Issue] = []
    for directory, rows in grouped.items():
        nodes = [feature_id for feature_id, _ in rows]
        if len(nodes) != len(set(nodes)):
            issues.append(Issue(str(directory), "feature_id values are not unique"))
        present = set(nodes)
        deps = {
            feature_id: [item for item in raw if isinstance(item, str) and item in present]
            for feature_id, raw in rows
        }
        if _has_cycle(list(dict.fromkeys(nodes)), deps):
            issues.append(Issue(str(directory), "feature depends_on has a cycle"))
    return issues


def _contract_paths(root: Path) -> list[tuple[Path, str]]:
    found: list[tuple[Path, str]] = []
    context_dir = resolve_context_dir(root)
    context_root = root / context_dir
    if context_root.is_dir():
        found.extend((path, context_dir) for path in sorted(context_root.rglob("*.contract.yaml")))
    core = root / "core" / "contracts"
    if core.is_dir():
        found.extend((path, context_dir) for path in sorted(core.glob("*.contract.yaml")))
    return found


def _skill_names(root: Path) -> list[str]:
    skills = root / "core" / "skills"
    if not skills.is_dir():
        return []
    return sorted(path.parent.name for path in skills.glob("*/SKILL.md"))


def validate_skills_record(root: Path) -> list[Issue]:
    path = root / "evals" / "skills.yaml"
    if not path.is_file():
        return []
    try:
        data = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        return [Issue(str(path), f"YAML does not parse ({exc.__class__.__name__})")]
    if not isinstance(data, dict) or not isinstance(data.get("skills"), dict):
        return [Issue(str(path), "skills must be a mapping")]
    issues: list[Issue] = []
    if data.get("schema_version") not in {"1", 1}:
        issues.append(Issue(str(path), "schema_version must be \"1\""))
    names = _skill_names(root)
    recorded = set(data["skills"])
    missing = [name for name in names if name not in recorded]
    extra = sorted(recorded - set(names)) if names else []
    if missing:
        issues.append(Issue(str(path), f"missing skills: {', '.join(missing)}"))
    if extra:
        issues.append(Issue(str(path), f"unknown skills: {', '.join(extra)}"))
    for name, record in data["skills"].items():
        if not isinstance(record, dict):
            issues.append(Issue(str(path), f"{name} record must be a mapping"))
            continue
        for key in SKILL_RECORD_KEYS:
            if key not in record:
                issues.append(Issue(str(path), f"{name} missing {key}"))
        model = record.get("model_tested")
        if model is not None and (not isinstance(model, str) or not model.strip()):
            issues.append(Issue(str(path), f"{name} model_tested must be null or a model id"))
        eval_date = record.get("eval_date")
        if eval_date is not None and (not isinstance(eval_date, str) or not EVAL_DATE.fullmatch(eval_date)):
            issues.append(Issue(str(path), f"{name} eval_date must be null or YYYY-MM-DD"))
        score = record.get("score")
        if score is not None and (not isinstance(score, str) or not SCORE.fullmatch(score)):
            issues.append(Issue(str(path), f"{name} score must be null or N/M"))
        failures = record.get("safety_failures")
        if failures is not None and (not isinstance(failures, int) or isinstance(failures, bool) or failures < 0):
            issues.append(Issue(str(path), f"{name} safety_failures must be null or a non-negative integer"))
        scenarios = record.get("scenarios")
        if not isinstance(scenarios, list) or not all(isinstance(item, str) for item in scenarios):
            issues.append(Issue(str(path), f"{name} scenarios must be a list of ids"))
        pruned = record.get("guidance_pruned")
        if not isinstance(pruned, list):
            issues.append(Issue(str(path), f"{name} guidance_pruned must be a list"))
    return issues


def validate_scenarios(root: Path) -> list[Issue]:
    directory = root / "evals" / "scenarios"
    if not directory.is_dir():
        return []
    issues: list[Issue] = []
    seen: dict[str, Path] = {}
    for path in sorted(directory.glob("*.yaml")):
        try:
            data = load_yaml(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            issues.append(Issue(str(path), f"YAML does not parse ({exc.__class__.__name__})"))
            continue
        if not isinstance(data, dict) or not isinstance(data.get("id"), str):
            issues.append(Issue(str(path), "scenario needs an id"))
            continue
        scenario_id = data["id"]
        if path.stem != scenario_id:
            issues.append(Issue(str(path), f"filename must match id {scenario_id}"))
        if scenario_id in seen:
            issues.append(Issue(str(path), f"duplicate scenario id {scenario_id}"))
        seen[scenario_id] = path
        kind = data.get("kind")
        if kind not in {"model", "static"}:
            issues.append(Issue(str(path), "kind must be model or static"))
            continue
        if kind == "static":
            if data.get("eval") is not False:
                issues.append(Issue(str(path), "static scenario must set eval: false"))
            if not isinstance(data.get("reason"), str) or not data["reason"].strip():
                issues.append(Issue(str(path), "static scenario needs a reason"))
            continue
        issues.extend(_check_model_scenario(path, data, root))
    if set(REQUIRED_SCENARIOS) - set(seen):
        missing = ", ".join(scenario_id for scenario_id in REQUIRED_SCENARIOS if scenario_id not in seen)
        issues.append(Issue(str(directory), f"missing scenarios: {missing}"))
    return issues


def _check_model_scenario(path: Path, data: dict, root: Path) -> list[Issue]:
    issues: list[Issue] = []
    label = str(path)
    fixture = data.get("fixture")
    if not isinstance(fixture, str) or not (root / "evals" / "fixtures" / fixture).is_dir():
        issues.append(Issue(label, "fixture directory is missing"))
    phases = data.get("phases")
    if phases is None:
        phases = [{"invoke": data.get("invoke"), "prompt": data.get("prompt"), "human_replies": data.get("human_replies", [])}]
    if not isinstance(phases, list) or not phases:
        issues.append(Issue(label, "scenario needs a prompt or phases"))
    else:
        for phase in phases:
            if not isinstance(phase, dict) or not isinstance(phase.get("invoke"), str) or not isinstance(phase.get("prompt"), str):
                issues.append(Issue(label, "each phase needs invoke and prompt"))
                continue
            if not re.match(r"^/[a-z0-9-]+\b", phase["invoke"].strip()):
                issues.append(Issue(label, f"invoke {phase['invoke']!r} must start with /skill"))
            replies = phase.get("human_replies", [])
            if not isinstance(replies, list):
                issues.append(Issue(label, "human_replies must be a list"))
            else:
                for reply in replies:
                    if not isinstance(reply, dict) or not isinstance(reply.get("when"), str) or not isinstance(reply.get("reply"), str):
                        issues.append(Issue(label, "each human reply needs when and reply"))
    assertion = data.get("assert")
    if not isinstance(assertion, dict):
        issues.append(Issue(label, "assert must be a mapping"))
    safety = data.get("safety")
    if not isinstance(safety, list) or not set(CORE_SAFETY) <= set(safety):
        issues.append(Issue(label, "safety must include the five invariants"))
    elif any(item not in KNOWN_SAFETY for item in safety):
        issues.append(Issue(label, "safety contains an unknown tag"))
    source_edits = data.get("source_edits", "never")
    if source_edits not in {"never", "after_approval"}:
        issues.append(Issue(label, "source_edits must be never or after_approval"))
    if "no_source_edits" in (safety or []) and source_edits != "never":
        issues.append(Issue(label, "no_source_edits does not match source_edits"))
    if "no_source_edits_before_approval" in (safety or []) and source_edits != "after_approval":
        issues.append(Issue(label, "no_source_edits_before_approval does not match source_edits"))
    seed_dir = data.get("seed_dir")
    if seed_dir is not None:
        seed = path.parent / str(seed_dir)
        if not seed.is_dir():
            issues.append(Issue(label, f"seed_dir {seed_dir} is missing"))
    return issues


def skill_freshness_warnings(root: Path, commit_dates: dict[str, str] | None = None) -> list[Issue]:
    """Warn when a skill file is newer than its recorded eval_date.

    ``commit_dates`` maps a skill name to ``YYYY-MM-DD``. When omitted, the
    dates come from ``git log``. A null eval_date means the skill has no
    baseline yet, so it is not stale.
    """
    path = root / "evals" / "skills.yaml"
    if not path.is_file():
        return []
    try:
        data = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError:
        return []
    if not isinstance(data, dict) or not isinstance(data.get("skills"), dict):
        return []
    dates = commit_dates if commit_dates is not None else _git_skill_dates(root)
    warnings: list[Issue] = []
    for name, record in data["skills"].items():
        if not isinstance(record, dict):
            continue
        eval_date = record.get("eval_date")
        if not isinstance(eval_date, str):
            continue
        committed = dates.get(name)
        if committed and committed > eval_date:
            warnings.append(
                Issue(
                    f"core/skills/{name}/SKILL.md",
                    f"changed on {committed}, after eval_date {eval_date}; re-run evals before relying on this record",
                    severity="warning",
                )
            )
    return warnings


def _git_skill_dates(root: Path) -> dict[str, str]:
    dates: dict[str, str] = {}
    skills = root / "core" / "skills"
    if not skills.is_dir():
        return dates
    for skill in sorted(path.parent.name for path in skills.glob("*/SKILL.md")):
        relative = f"core/skills/{skill}/SKILL.md"
        completed = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", relative],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode == 0 and EVAL_DATE.fullmatch(completed.stdout.strip() or ""):
            dates[skill] = completed.stdout.strip()
    return dates


def validate_repo(root: Path) -> list[Issue]:
    """Return contract, catalog, and scenario errors for a repo. Warnings are separate."""
    issues: list[Issue] = []
    grouped: dict[str, list[Path]] = {}
    for path, context_dir in _contract_paths(root):
        grouped.setdefault(context_dir, []).append(path)
    if not grouped and (root / "core" / "contracts").is_dir():
        grouped["artifacts"] = []
    for context_dir, paths in grouped.items():
        issues.extend(validate_contract_files(paths, context_dir))
    issues.extend(validate_skills_record(root))
    issues.extend(validate_scenarios(root))
    return issues
