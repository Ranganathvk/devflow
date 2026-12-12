"""Command-line entry point for devflow-ai."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from devflow_ai import __version__
from devflow_ai import installer
from devflow_ai.agents import AGENTS, AgentSpec
from devflow_ai.installer import InstallScope

app = typer.Typer(
    name="devflow-ai",
    help=(
        "AI-assisted software engineering workflow framework.\n\n"
        "Quick start:\n"
        "  devflow-ai install --scope repo\n"
        "  devflow-ai install --scope repo --agent cursor\n"
        "  devflow-ai cursor install --scope repo\n"
        "  devflow-ai validate\n"
        "  devflow-ai tokens\n"
        "  devflow-ai eval --dry-run --all"
    ),
    no_args_is_help=True,
)
console = Console()


def _write_step_summary(text: str) -> None:
    """Append ``text`` to ``GITHUB_STEP_SUMMARY`` when that file is set."""
    path = os.environ.get("GITHUB_STEP_SUMMARY", "").strip()
    if not path or not text:
        return
    body = text if text.endswith("\n") else text + "\n"
    try:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(body)
    except OSError as exc:
        typer.echo(f"eval: could not write GITHUB_STEP_SUMMARY: {exc}", err=True)

PathOption = Annotated[
    Path,
    typer.Option(
        "--path",
        "-p",
        help="Target repository path (used with --scope repo).",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
]
ScopeOption = Annotated[
    InstallScope | None,
    typer.Option(
        "--scope",
        "-s",
        help="Install scope: repo (this project) or global (all projects).",
        case_sensitive=False,
    ),
]
ContextDirOption = Annotated[
    str | None,
    typer.Option(
        "--context-dir",
        "-c",
        help="Workflow context folder name (repo install only). Default: artifacts.",
    ),
]
AgentOption = Annotated[
    str,
    typer.Option(
        "--agent",
        "-a",
        help="Coding agent: cursor, claude, or copilot.",
        case_sensitive=False,
    ),
]


@app.command()
def version() -> None:
    """Print the installed devflow-ai version."""
    console.print(f"devflow-ai {__version__}")


@app.command("install")
def install_command(
    scope: ScopeOption = InstallScope.REPO,
    agent: AgentOption = "cursor",
    path: PathOption = Path.cwd(),
    context_dir: ContextDirOption = None,
) -> None:
    """Attach devflow to a repository or install skills for all projects."""
    agent_id = agent.strip().lower()
    if agent_id not in AGENTS:
        known = ", ".join(sorted(AGENTS))
        console.print(f"[red]Error:[/red] Unknown agent {agent!r}. Supported: {known}")
        raise typer.Exit(code=1)
    _run_install(agent_id, path, scope, context_dir)


def _prompt_scope(agent: AgentSpec, target: Path) -> InstallScope:
    mirror = (
        f"{agent.repo_skills_dir(target).parent}/"
        if agent.id != "copilot"
        else ".github/ and AGENTS.md"
    )
    global_skills = agent.global_skills_dir()

    console.print()
    console.print(
        f"[bold]Where should devflow be installed for {agent.display_name}?[/bold]",
    )
    console.print()
    console.print("  [1] This repository")
    console.print("      Framework files, artifacts, and agent artifacts in the target repo")
    console.print(f"      Target: [cyan]{target}[/cyan]")
    console.print(f"      Artifacts: [cyan]{mirror}[/cyan]")
    console.print()
    console.print(f"  [2] {agent.global_scope_label()}")
    console.print(f"      Skills and harness in [cyan]{global_skills.parent}[/cyan]")
    console.print()

    while True:
        choice = typer.prompt("Choose 1 or 2", default="1").strip().lower()
        if choice in {"1", "repo", "repository", "this repo", "this repository"}:
            return InstallScope.REPO
        if choice in {"2", "global", "all", "user"}:
            return InstallScope.GLOBAL
        console.print("[red]Please enter 1 (repository) or 2 (all projects).[/red]")


def _run_install(
    agent_id: str,
    path: Path,
    scope: InstallScope | None,
    context_dir: str | None,
) -> None:
    agent = AGENTS[agent_id]
    chosen = scope if scope is not None else _prompt_scope(agent, path)

    try:
        for line in installer.install(
            path,
            scope=chosen,
            agent_id=agent_id,
            context_dir=context_dir if chosen == InstallScope.REPO else None,
        ):
            console.print(line)
    except (FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(code=1) from None


def _register_agent_install(agent_id: str, agent_app: typer.Typer) -> None:
    @agent_app.command("install")
    def agent_install_command(
        scope: ScopeOption = InstallScope.REPO,
        path: PathOption = Path.cwd(),
        context_dir: ContextDirOption = None,
    ) -> None:
        """Attach devflow to a repository or install skills for all projects."""
        _run_install(agent_id, path, scope, context_dir)


for _agent_id in AGENTS:
    _agent_app = typer.Typer(help=f"{AGENTS[_agent_id].display_name} adapter commands.")
    app.add_typer(_agent_app, name=_agent_id)
    _register_agent_install(_agent_id, _agent_app)


@app.command("validate")
def validate_command(
    path: Annotated[
        Path,
        typer.Option("--path", "-p", exists=True, file_okay=False, dir_okay=True, resolve_path=True),
    ] = Path.cwd(),
    strict: Annotated[
        bool,
        typer.Option("--strict", help="Treat a stale skill-eval record as an error."),
    ] = False,
) -> None:
    """Check contracts, scenario files, and the skill-eval record."""
    from devflow_ai.validate import skill_freshness_warnings, validate_repo

    issues = validate_repo(path)
    warnings = skill_freshness_warnings(path)
    for issue in issues + warnings:
        typer.echo(issue.format())
    if issues or (strict and warnings):
        raise typer.Exit(code=1)
    typer.echo(f"validate: ok ({len(warnings)} stale-eval warning(s))")


@app.command("tokens")
def tokens_command(
    path: Annotated[
        Path,
        typer.Option("--path", "-p", exists=True, file_okay=False, dir_okay=True, resolve_path=True),
    ] = Path.cwd(),
    base: Annotated[
        str | None,
        typer.Option("--base", help="Git ref to diff skill token estimates against."),
    ] = None,
) -> None:
    """Print per-skill token estimates (characters // 4)."""
    from devflow_ai.tokens import format_token_report, skill_token_rows

    try:
        rows = skill_token_rows(path, base=base)
    except FileNotFoundError as exc:
        typer.echo(f"tokens: {exc}", err=True)
        raise typer.Exit(code=1) from None
    typer.echo(format_token_report(rows))


@app.command("eval")
def eval_command(
    path: Annotated[
        Path,
        typer.Option("--path", "-p", exists=True, file_okay=False, dir_okay=True, resolve_path=True),
    ] = Path.cwd(),
    all_scenarios: Annotated[bool, typer.Option("--all", help="Run every model scenario.")] = False,
    scenario: Annotated[str | None, typer.Option("--scenario", help="Run one scenario id, such as E3.")] = None,
    model: Annotated[str | None, typer.Option("--model", help="Model id sent to the API.")] = None,
    variants: Annotated[
        str,
        typer.Option("--variants", help="Comma-separated: full, no-guidance."),
    ] = "full",
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="List scenarios and exit. Does not call a model."),
    ] = False,
    results: Annotated[
        Path | None,
        typer.Option("--results", help="Existing results file to judge, score, or record."),
    ] = None,
    judge: Annotated[
        bool,
        typer.Option("--judge", help="Ask the model to set correctness to 0, 1, or 2."),
    ] = False,
    set_correctness: Annotated[
        str | None,
        typer.Option("--set-correctness", help="Rubric scores, for example E1=2,E3=1."),
    ] = None,
    record: Annotated[
        bool,
        typer.Option("--record", help="Update evals/skills.yaml from the full variant."),
    ] = False,
    temperature: Annotated[
        float | None,
        typer.Option(
            "--temperature",
            help="Sampling temperature. Defaults to SKILL_EVAL_TEMPERATURE or 0.",
        ),
    ] = None,
    fail_on_incomplete: Annotated[
        bool,
        typer.Option(
            "--fail-on-incomplete",
            help=(
                "Exit 1 when a scenario is incomplete. "
                "API and auth errors exit 1 either way."
            ),
        ),
    ] = False,
) -> None:
    """Run skill scenarios, or score a results file. E7 is not a model eval."""
    from devflow_ai.eval_runner import (
        attach_sampling_note,
        client_from_env,
        document_has_api_error,
        find_framework_root,
        format_report,
        incomplete_warning,
        judge_scenario,
        load_results,
        load_scenarios,
        model_scenarios,
        parse_correctness_assignments,
        parse_variants,
        plan_dry_run,
        prunable_skills,
        row_is_incomplete,
        run_eval,
        set_correctness as apply_score,
        update_skills_record,
        write_results,
        write_skills_file,
    )
    from devflow_ai.yamlutil import load_yaml
    import yaml

    try:
        root = find_framework_root(path)
        chosen = parse_variants(variants)
    except (FileNotFoundError, ValueError) as exc:
        typer.echo(f"eval: {exc}", err=True)
        raise typer.Exit(code=2) from None

    if all_scenarios and scenario:
        typer.echo("eval: pass --all or --scenario, not both", err=True)
        raise typer.Exit(code=2)

    if dry_run:
        if results is not None:
            typer.echo("eval: --dry-run does not read or write a results file", err=True)
            raise typer.Exit(code=2)
        typer.echo(plan_dry_run(root, variants=chosen, model=model, scenario_id=scenario))
        return

    if results is not None and (all_scenarios or scenario):
        typer.echo("eval: pass --results on its own, or run scenarios without it", err=True)
        raise typer.Exit(code=2)

    assignments = None
    live_client = None
    if set_correctness:
        try:
            assignments = parse_correctness_assignments(set_correctness)
        except ValueError as exc:
            typer.echo(f"eval: {exc}", err=True)
            raise typer.Exit(code=2) from None

    if results is not None:
        if not results.is_file():
            typer.echo(f"eval: results file not found: {results}", err=True)
            raise typer.Exit(code=2)
        document = load_results(results)
        output = results
    else:
        if not all_scenarios and not scenario:
            typer.echo("eval: pass --all, --scenario, or --results", err=True)
            raise typer.Exit(code=2)
        if not model:
            typer.echo("eval: --model is required for a real run. Use --dry-run to skip the API.", err=True)
            raise typer.Exit(code=2)
        try:
            catalog = load_scenarios(root)
            selected = [item for item in catalog if item.get("id") == scenario] if scenario else model_scenarios(catalog)
            if scenario and not selected:
                raise ValueError(f"Unknown scenario {scenario}")
            if scenario and selected[0].get("kind") == "static":
                typer.echo(f"eval: {scenario} is static. {selected[0].get('reason', '')}")
                return
            live_client = client_from_env(temperature=temperature)
        except (RuntimeError, ValueError) as exc:
            typer.echo(f"eval: {exc}", err=True)
            raise typer.Exit(code=1) from None
        document = run_eval(
            root,
            model=model,
            scenarios=[item for item in selected if item.get("kind") != "static"],
            variants=chosen,
            client=live_client,
        )
        output = write_results(root, document)

    notes: list[str] = []
    try:
        if assignments:
            for bucket in (document.get("variants") or {}).values():
                for scenario_id, score in assignments.items():
                    row = (bucket.get("scenarios") or {}).get(scenario_id)
                    if row is None:
                        raise ValueError(f"{scenario_id} is not in the results")
                    apply_score(row, score, "rubric")
            document["correctness"] = "rubric"
        if judge:
            judge_model = model or document.get("model")
            if not isinstance(judge_model, str) or not judge_model:
                raise RuntimeError("--judge needs --model")
            if live_client is None:
                live_client = client_from_env(temperature=temperature)
            judged = True
            for bucket in (document.get("variants") or {}).values():
                for row in (bucket.get("scenarios") or {}).values():
                    if row_is_incomplete(row):
                        judged = False
                        notes.append(f"{row.get('id')}: incomplete run, not judged")
                        continue
                    if row.get("automatic_total") is None:
                        judged = False
                        continue
                    scored = judge_scenario(live_client, judge_model, row)
                    if scored is None:
                        judged = False
                        notes.append(f"{row.get('id')}: judge reply had no correctness line; left null")
                    else:
                        apply_score(row, scored, "judge")
            document["correctness"] = "judge" if judged else document.get("correctness", "unscored")
            attach_sampling_note(document, live_client)
        if record:
            skills_path = root / "evals" / "skills.yaml"
            skills_doc = load_yaml(skills_path.read_text(encoding="utf-8"))
            if not isinstance(skills_doc, dict):
                raise ValueError("evals/skills.yaml is not a mapping")
            notes.extend(update_skills_record(skills_doc, document))
            write_skills_file(skills_path, skills_doc)
    except (RuntimeError, ValueError) as exc:
        typer.echo(f"eval: {exc}", err=True)
        raise typer.Exit(code=1) from None

    if assignments or judge:
        output.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")
    skills_doc = load_yaml((root / "evals" / "skills.yaml").read_text(encoding="utf-8"))
    prunable = prunable_skills(document, skills_doc if isinstance(skills_doc, dict) else {})
    typer.echo(format_report(document, prunable))
    for note in notes:
        typer.echo(note)
    typer.echo(f"results: {output}")
    warning = incomplete_warning(document)
    if warning:
        typer.echo(warning, err=True)
        _write_step_summary(warning)
    # Incomplete harness stops stay out of the baseline and do not fail the job.
    # API and auth errors still do. --fail-on-incomplete restores the old exit.
    if document_has_api_error(document) or (fail_on_incomplete and warning):
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
