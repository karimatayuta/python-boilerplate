"""CLI application using Typer."""

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(rich_markup_mode="rich")
console = Console()


@app.command()
def hello(
    name: str = typer.Option("world", help="Name to greet"),
    loud: bool = typer.Option(False, "--loud", "-l", help="Print in uppercase"),
) -> None:
    """Say hello to someone.

    Example:
        boilerplate hello --name Claude
        boilerplate hello -l --name "Claude Code"
    """
    message = f"Hello, {name}!"
    if loud:
        message = message.upper()
    console.print(f"[bold green]{message}[/bold green]")


@app.command()
def version() -> None:
    """Show application version."""
    console.print("[bold]python-boilerplate[/bold] version [cyan]0.1.0[/cyan]")


@app.command()
def info() -> None:
    """Show system information."""
    table = Table(title="System Information")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")

    table.add_row("Python", "✅ 3.13+")
    table.add_row("Type Hints", "✅ Enabled")
    table.add_row("Logging", "✅ Loguru")
    table.add_row("CLI", "✅ Typer + Rich")
    table.add_row("Config", "✅ Pydantic V2")
    table.add_row("LLM", "✅ LiteLLM")

    console.print(table)


if __name__ == "__main__":
    app()
