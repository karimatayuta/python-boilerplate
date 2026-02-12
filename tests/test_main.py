"""Tests for the main module."""

from src.main import main


def test_main_runs_without_error(capsys) -> None:
    """Test that main() executes without raising exceptions."""
    main()
    captured = capsys.readouterr()
    # Rich output goes to stderr by default
    assert "Python Boilerplate" in captured.out or "Python Boilerplate" in captured.err


def test_settings_default_values() -> None:
    """Test that Settings has correct default values."""
    from src.config import Settings

    settings = Settings()
    assert settings.app_env == "development"
    assert settings.log_level == "INFO"


def test_example_model() -> None:
    """Test the ExampleModel from models.base."""
    from src.models.base import ExampleModel

    model = ExampleModel(name="test", value=42, description="A test model")
    assert model.name == "test"
    assert model.value == 42
    assert model.description == "A test model"
