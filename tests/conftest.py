"""Pytest configuration and fixtures."""

from collections.abc import AsyncGenerator

import httpx
import pytest
from loguru import logger
from src.config import Settings, get_settings


@pytest.fixture(autouse=True)
def suppress_loguru():
    """Suppress loguru output during tests to avoid I/O errors with xdist."""
    logger.remove()
    yield
    logger.remove()


@pytest.fixture
def test_settings() -> Settings:
    """Provide test settings with safe defaults."""
    return Settings(
        app_env="testing",
        log_level="DEBUG",
    )


@pytest.fixture(autouse=True)
def reset_settings_cache() -> None:
    """Reset the settings cache before each test."""
    get_settings.cache_clear()


@pytest.fixture
async def async_client() -> AsyncGenerator[httpx.AsyncClient]:
    """Provide an async HTTP client for testing.

    This fixture yields an httpx.AsyncClient and handles cleanup.
    """
    async with httpx.AsyncClient(
        base_url="http://test.example.com",
        timeout=30.0,
    ) as client:
        yield client
