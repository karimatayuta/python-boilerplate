"""Main entry point for the application."""

from rich.console import Console
from tqdm import tqdm

from .config import get_settings
from .logger import logger, set_log_level

console = Console()


def main() -> None:
    """Main entry point for the application."""
    settings = get_settings()

    # Set log level from settings
    set_log_level(settings.log_level)

    logger.info("Starting Python Boilerplate")
    logger.info(f"Environment: {settings.app_env}")
    logger.info(f"Log Level: {settings.log_level}")

    # Example progress bar (TQDM + Rich integration)
    console.print("\n[yellow]Initializing...[/yellow]")
    for _ in tqdm(range(5), desc="Loading modules"):
        pass

    logger.success("Application ready")
    console.print("\n[bold]Ready![/bold] Start building something amazing.")


if __name__ == "__main__":
    main()
