# ---
# entity_id: jadecli-cli
# entity_name: JadeCLI Command Line Interface
# entity_type_id: module
# entity_path: jadecli/cli.py
# entity_language: python
# entity_state: active
# entity_created: 2026-01-22T22:00:00Z
# entity_exports: [main, cli]
# entity_dependencies: [click, rich, settings, build, workflows]
# entity_callers: [console_scripts]
# entity_semver_impact: minor
# entity_actors: [dev, claude]
# ---

"""
JadeCLI - Command Line Interface.

Usage:
    jadecli [OPTIONS] COMMAND [ARGS]...
    jade [OPTIONS] COMMAND [ARGS]...

Commands:
    build       Run build with diagnostics
    review      Run PR review workflow
    cache       Cache management commands
    settings    View/update settings
    version     Show version info
"""

from __future__ import annotations

import click
from rich.console import Console
from rich.table import Table

from jadecli import __version__
from jadecli.settings import get_settings

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="jadecli")
@click.option("--debug/--no-debug", default=False, help="Enable debug mode")
@click.pass_context
def cli(ctx: click.Context, debug: bool) -> None:
    """JadeCLI - Modern Development Toolkit with AI-First Workflows."""
    ctx.ensure_object(dict)
    ctx.obj["debug"] = debug
    ctx.obj["settings"] = get_settings()


@cli.command()
@click.option("--tests/--no-tests", default=True, help="Include tests")
@click.option("--coderabbit/--no-coderabbit", default=False, help="Include CodeRabbit")
@click.option("--fix/--no-fix", default=False, help="Auto-fix issues")
@click.pass_context
def build(ctx: click.Context, tests: bool, coderabbit: bool, fix: bool) -> None:
    """Run build with priority-based diagnostics."""
    from jadecli.build import run_build

    console.print("[cyan]Running build diagnostics...[/cyan]")

    result = run_build(
        include_tests=tests,
        include_coderabbit=coderabbit,
        auto_fix=fix,
    )

    # Display results
    if result.blocking_issues:
        console.print(f"[red]✗ {len(result.blocking_issues)} blocking issues[/red]")
        for issue in result.blocking_issues[:5]:
            console.print(f"  [red]• {issue}[/red]")
    else:
        console.print("[green]✓ No blocking issues[/green]")

    if result.should_proceed:
        console.print("\n[green]Ready for commit![/green]")
    else:
        console.print("\n[red]Fix blocking issues before proceeding.[/red]")
        raise SystemExit(1)


@cli.command()
@click.option("--base", default="main", help="Base branch for comparison")
@click.option("--local/--no-local", default=True, help="Run local diagnostics")
@click.option("--coderabbit/--no-coderabbit", default=True, help="Run CodeRabbit")
@click.option("--submit/--no-submit", default=False, help="Create PR after review")
@click.pass_context
def review(
    ctx: click.Context, base: str, local: bool, coderabbit: bool, submit: bool
) -> None:
    """Run PR review workflow chain."""
    from jadecli.workflows.coderabbit_chain import PRReviewWorkflow

    workflow = PRReviewWorkflow()
    console.print(f"[cyan]Running review workflow (base: {base})...[/cyan]")

    result = workflow.full_review_chain(
        base_branch=base,
        include_local=local,
        include_coderabbit=coderabbit,
    )

    if result.passed:
        console.print("[green]✓ Review passed![/green]")
        if submit:
            console.print("[cyan]Creating PR...[/cyan]")
            # TODO: Implement PR creation
    else:
        console.print("[red]✗ Review failed[/red]")
        for finding in result.findings[:5]:
            console.print(f"  [red]• {finding}[/red]")
        raise SystemExit(1)


@cli.group()
def cache() -> None:
    """Cache management commands."""
    pass


@cache.command("stats")
def cache_stats() -> None:
    """Show cache statistics."""
    from jadecli.cache.topic_cache import get_cache_stats

    stats = get_cache_stats()

    table = Table(title="Cache Statistics")
    table.add_column("Topic", style="cyan")
    table.add_column("Size", justify="right")
    table.add_column("Hits", justify="right", style="green")
    table.add_column("Misses", justify="right", style="yellow")
    table.add_column("Hit Rate", justify="right")

    for topic, stat in stats.items():
        hit_rate = (
            f"{stat['hits'] / (stat['hits'] + stat['misses']) * 100:.1f}%"
            if (stat["hits"] + stat["misses"]) > 0
            else "N/A"
        )
        table.add_row(
            topic,
            str(stat["size"]),
            str(stat["hits"]),
            str(stat["misses"]),
            hit_rate,
        )

    console.print(table)


@cache.command("clear")
@click.option("--topic", help="Clear specific topic (or all)")
@click.confirmation_option(prompt="Are you sure you want to clear the cache?")
def cache_clear(topic: str | None) -> None:
    """Clear cache entries."""
    from jadecli.cache.topic_cache import clear_cache

    clear_cache(topic)
    if topic:
        console.print(f"[green]✓ Cleared cache for topic: {topic}[/green]")
    else:
        console.print("[green]✓ Cleared all caches[/green]")


@cli.command()
@click.option("--show-secrets/--hide-secrets", default=False, help="Show secret values")
def settings(show_secrets: bool) -> None:
    """View current settings."""
    settings = get_settings()
    safe_dict = settings.to_safe_dict()

    table = Table(title="JadeCLI Settings")
    table.add_column("Setting", style="cyan")
    table.add_column("Value")

    for key, value in safe_dict.items():
        if "api_key" in key.lower() or "token" in key.lower():
            if not show_secrets and value != "<not set>":
                value = "****" + value[-4:] if len(str(value)) > 4 else "****"
        table.add_row(key, str(value))

    console.print(table)


@cli.command()
def version() -> None:
    """Show version information."""
    console.print(f"[cyan]jadecli[/cyan] version [green]{__version__}[/green]")


def main() -> None:
    """Entry point for the CLI."""
    cli()


if __name__ == "__main__":
    main()
