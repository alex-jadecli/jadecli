"""Main Typer application for JadeFlow CLI."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

import jade
from jade.core.decorators import build_dag, clear_registry, get_flow, list_flows
from jade.core.executor import SequentialExecutor
from jade.core.models import FlowRun, FlowState, TaskState

console = Console()
app = typer.Typer(
    name="jade",
    help="JadeFlow — AI-Native Workflow Orchestration",
    no_args_is_help=True,
)


def _load_workflow_file(file_path: str) -> None:
    """Import a Python file to register its flows."""
    path = Path(file_path).resolve()
    if not path.exists():
        console.print(f"[red]Error:[/red] File not found: {path}")
        raise typer.Exit(1)

    # Add parent dir to path so imports work
    parent = str(path.parent)
    if parent not in sys.path:
        sys.path.insert(0, parent)

    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)


@app.command()
def version() -> None:
    """Show JadeFlow version."""
    console.print(f"JadeFlow v{jade.__version__}")


@app.command()
def init(
    name: str = typer.Argument("my_project", help="Project name"),
    directory: str = typer.Option(".", help="Directory to initialize in"),
) -> None:
    """Initialize a new JadeFlow project."""
    project_dir = Path(directory).resolve() / name
    project_dir.mkdir(parents=True, exist_ok=True)

    # Create basic structure
    (project_dir / "workflows").mkdir(exist_ok=True)
    (project_dir / "workflows" / "__init__.py").touch()

    # Create a sample workflow
    sample = project_dir / "workflows" / "hello.py"
    if not sample.exists():
        sample.write_text(
            '''"""Sample JadeFlow workflow."""

from jade.core import flow, task


@task(name="greet")
def greet():
    print("Hello from JadeFlow!")
    return {"message": "Hello, World!"}


@task(name="celebrate", depends_on=["greet"])
def celebrate(upstream):
    msg = upstream["greet"]["message"]
    print(f"Received: {msg}")
    return {"status": "done"}


@flow(name="hello_world", description="A simple hello world workflow")
def hello_world():
    return [greet, celebrate]
'''
        )

    # Create a basic jadeflow config
    config = project_dir / "jadeflow.toml"
    if not config.exists():
        config.write_text(
            f"""[project]
name = "{name}"
version = "0.1.0"

[settings]
db_path = ".jade/jadeflow.db"
log_level = "INFO"
"""
        )

    console.print(f"[green]Initialized JadeFlow project:[/green] {project_dir}")
    console.print("  workflows/hello.py — sample workflow")
    console.print("  jadeflow.toml — project configuration")
    console.print("\nRun: [bold]jade run workflows/hello.py hello_world[/bold]")


@app.command()
def run(
    file: str = typer.Argument(..., help="Path to workflow Python file"),
    flow_name: str = typer.Argument(..., help="Name of the flow to run"),
) -> None:
    """Execute a workflow."""
    clear_registry()
    _load_workflow_file(file)

    flow_spec = get_flow(flow_name)
    if not flow_spec:
        available = [f.name for f in list_flows()]
        console.print(f"[red]Error:[/red] Flow '{flow_name}' not found.")
        if available:
            console.print(f"Available flows: {', '.join(available)}")
        raise typer.Exit(1)

    console.print(f"[bold]Running flow:[/bold] {flow_name}")

    dag = build_dag(flow_spec)
    flow_run = FlowRun(flow_name=flow_name)
    executor = SequentialExecutor()
    result = executor.run(dag, flow_run)

    # Display results
    _print_run_results(result)

    if result.state == FlowState.FAILED:
        raise typer.Exit(1)


@app.command()
def status(
    file: str = typer.Argument(..., help="Path to workflow Python file"),
) -> None:
    """Show available flows in a workflow file."""
    clear_registry()
    _load_workflow_file(file)

    flows = list_flows()
    if not flows:
        console.print("[yellow]No flows found in this file.[/yellow]")
        raise typer.Exit(0)

    table = Table(title="Available Flows")
    table.add_column("Name", style="cyan")
    table.add_column("Schedule", style="green")
    table.add_column("Description")

    for f in flows:
        table.add_row(f.name, f.schedule or "—", f.description or "—")

    console.print(table)


@app.command()
def validate(
    file: str = typer.Argument(..., help="Path to workflow Python file"),
    flow_name: str = typer.Argument(..., help="Name of the flow to validate"),
) -> None:
    """Validate a workflow DAG."""
    clear_registry()
    _load_workflow_file(file)

    flow_spec = get_flow(flow_name)
    if not flow_spec:
        console.print(f"[red]Error:[/red] Flow '{flow_name}' not found.")
        raise typer.Exit(1)

    dag = build_dag(flow_spec)
    issues = dag.validate()

    if issues:
        console.print(f"[red]Validation failed for '{flow_name}':[/red]")
        for issue in issues:
            console.print(f"  - {issue}")
        raise typer.Exit(1)

    execution_order = dag.resolve()
    console.print(f"[green]Flow '{flow_name}' is valid.[/green]")
    console.print(f"Tasks ({dag.task_count}): {' -> '.join(t.name for t in execution_order)}")


@app.command()
def graph(
    file: str = typer.Argument(..., help="Path to workflow Python file"),
    flow_name: str = typer.Argument(..., help="Name of the flow to graph"),
) -> None:
    """Show ASCII DAG visualization."""
    clear_registry()
    _load_workflow_file(file)

    flow_spec = get_flow(flow_name)
    if not flow_spec:
        console.print(f"[red]Error:[/red] Flow '{flow_name}' not found.")
        raise typer.Exit(1)

    dag = build_dag(flow_spec)
    execution_order = dag.resolve()

    console.print(f"[bold]DAG: {flow_name}[/bold]\n")

    for i, task_spec in enumerate(execution_order):
        prefix = "  " if i > 0 else ""
        arrow = "-> " if i > 0 else "   "
        deps = ""
        if task_spec.depends_on:
            deps = f" [dim](depends: {', '.join(task_spec.depends_on)})[/dim]"
        console.print(f"{prefix}{arrow}[cyan]{task_spec.name}[/cyan]{deps}")
        if i < len(execution_order) - 1:
            console.print("     |")


def _print_run_results(flow_run: FlowRun) -> None:
    """Print a summary table of flow run results."""
    state_colors = {
        TaskState.SUCCESS: "green",
        TaskState.FAILED: "red",
        TaskState.UPSTREAM_FAILED: "yellow",
        TaskState.SKIPPED: "dim",
        TaskState.RUNNING: "blue",
        TaskState.PENDING: "white",
    }
    flow_color = "green" if flow_run.state == FlowState.SUCCESS else "red"

    table = Table(title=f"Flow: {flow_run.flow_name}")
    table.add_column("Task", style="cyan")
    table.add_column("State")
    table.add_column("Attempt", justify="right")
    table.add_column("Error")

    for name, result in flow_run.task_results.items():
        color = state_colors.get(result.state, "white")
        table.add_row(
            name,
            f"[{color}]{result.state.value}[/{color}]",
            str(result.attempt),
            result.error or "—",
        )

    console.print(table)
    console.print(f"\n[{flow_color}]Flow state: {flow_run.state.value}[/{flow_color}]")


def main() -> None:
    """Entry point for the jade CLI."""
    app()
