"""Tests for CLI module."""

from src.cli import app
from typer.testing import CliRunner

runner = CliRunner()


def test_hello_default():
    """Test hello command with default name."""
    result = runner.invoke(app, ["hello"])
    assert result.exit_code == 0
    assert "Hello, world!" in result.stdout


def test_hello_with_name():
    """Test hello command with custom name."""
    result = runner.invoke(app, ["hello", "--name", "Claude"])
    assert result.exit_code == 0
    assert "Hello, Claude!" in result.stdout


def test_hello_loud():
    """Test hello command with loud flag."""
    result = runner.invoke(app, ["hello", "--loud", "--name", "test"])
    assert result.exit_code == 0
    assert "HELLO, TEST!" in result.stdout


def test_hello_short_flag():
    """Test hello command with short flag."""
    result = runner.invoke(app, ["hello", "-l", "--name", "short"])
    assert result.exit_code == 0
    assert "HELLO, SHORT!" in result.stdout


def test_version():
    """Test version command."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout


def test_info():
    """Test info command."""
    result = runner.invoke(app, ["info"])
    assert result.exit_code == 0
    assert "System Information" in result.stdout
    assert "Python" in result.stdout
    assert "Typer" in result.stdout
