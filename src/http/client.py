"""HTTP client with retry logic using httpx and tenacity."""

import logging
from collections.abc import AsyncGenerator
from typing import Any

import httpx
from loguru import logger
from tenacity import (
    before_sleep_log,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

# Retry configuration for API calls
RETRY_CONFIG = {
    "stop": stop_after_attempt(3),
    "wait": wait_exponential(multiplier=1, min=2, max=60),
    "retry": retry_if_exception_type(
        (httpx.TimeoutException, httpx.NetworkError, httpx.RemoteProtocolError)
    ),
    "before_sleep": before_sleep_log(logger, logging.WARNING),
}


class HTTPClient:
    """HTTP client with automatic retry logic."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 30.0,
        headers: dict[str, str] | None = None,
    ) -> None:
        """Initialize HTTP client.

        Args:
            base_url: Base URL for all requests
            timeout: Request timeout in seconds
            headers: Default headers for all requests
        """
        self.base_url = base_url
        self.timeout = timeout
        self.default_headers = headers or {}

    @retry(**RETRY_CONFIG)
    def get(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Send GET request with retry logic.

        Args:
            endpoint: API endpoint (path relative to base_url if set)
            params: Query parameters

        Returns:
            JSON response as dictionary

        Raises:
            httpx.HTTPError: After all retries are exhausted
        """
        url = self._build_url(endpoint)
        response = httpx.get(
            url,
            params=params,
            headers=self.default_headers,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    @retry(**RETRY_CONFIG)
    def post(
        self,
        endpoint: str,
        data: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Send POST request with retry logic.

        Args:
            endpoint: API endpoint
            data: Form data to send
            json: JSON data to send

        Returns:
            JSON response as dictionary
        """
        url = self._build_url(endpoint)
        response = httpx.post(
            url,
            data=data,
            json=json,
            headers=self.default_headers,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    async def aget(
        self, endpoint: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Async GET request with retry logic."""
        return await fetch_async(
            self._build_url(endpoint), params=params, headers=self.default_headers
        )

    async def apost(
        self,
        endpoint: str,
        data: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Async POST request with retry logic."""
        url = self._build_url(endpoint)
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                url, data=data, json=json, headers=self.default_headers
            )
            response.raise_for_status()
            return response.json()

    async def stream(
        self, endpoint: str, chunk_size: int = 8192
    ) -> AsyncGenerator[bytes]:
        """Stream response in chunks.

        Args:
            endpoint: API endpoint
            chunk_size: Size of chunks in bytes

        Yields:
            Bytes chunks from the response
        """
        url = self._build_url(endpoint)
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream("GET", url) as response:
                response.raise_for_status()
                async for chunk in response.aiter_bytes(chunk_size):
                    yield chunk

    def _build_url(self, endpoint: str) -> str:
        """Build full URL from base_url and endpoint.

        Args:
            endpoint: API endpoint path

        Returns:
            Full URL string
        """
        if self.base_url and not endpoint.startswith(("http://", "https://")):
            return f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        return endpoint


@retry(**RETRY_CONFIG)
def fetch(url: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
    """Simple fetch function with retry logic.

    Args:
        url: Full URL to fetch
        params: Query parameters

    Returns:
        JSON response as dictionary
    """
    response = httpx.get(url, params=params, timeout=30.0)
    response.raise_for_status()
    return response.json()


@retry(**RETRY_CONFIG)
async def fetch_async(
    url: str,
    params: dict[str, Any] | None = None,
    headers: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Async fetch function with retry logic.

    Args:
        url: Full URL to fetch
        params: Query parameters
        headers: Request headers

    Returns:
        JSON response as dictionary
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        return response.json()


async def fetch_multiple(urls: list[str]) -> list[dict[str, Any]]:
    """Fetch multiple URLs concurrently.

    Args:
        urls: List of URLs to fetch

    Returns:
        List of JSON responses
    """
    import asyncio

    tasks = [fetch_async(url) for url in urls]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    responses: list[dict[str, Any]] = []
    for i, result in enumerate(results):
        if isinstance(result, BaseException):
            logger.error(f"Failed to fetch {urls[i]}: {result}")
        else:
            responses.append(result)
    return responses
