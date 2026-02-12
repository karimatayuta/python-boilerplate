"""Tests for HTTP client module."""

from unittest.mock import patch

import pytest
from src.http.client import HTTPClient, fetch


@pytest.fixture
def http_client():
    """Provide an HTTPClient instance for testing."""
    return HTTPClient(base_url="https://api.example.com", timeout=10.0)


class TestHTTPClient:
    """Tests for HTTPClient class."""

    def test_init_default(self):
        """Test HTTPClient initialization with defaults."""
        client = HTTPClient()
        assert client.base_url is None
        assert client.timeout == 30.0
        assert client.default_headers == {}

    def test_init_with_params(self):
        """Test HTTPClient initialization with parameters."""
        client = HTTPClient(
            base_url="https://api.example.com",
            timeout=60.0,
            headers={"Authorization": "Bearer token"},
        )
        assert client.base_url == "https://api.example.com"
        assert client.timeout == 60.0
        assert client.default_headers == {"Authorization": "Bearer token"}

    def test_build_url_without_base(self):
        """Test URL building without base_url."""
        client = HTTPClient()
        assert client._build_url("https://example.com/api") == "https://example.com/api"
        assert client._build_url("endpoint") == "endpoint"

    def test_build_url_with_base(self):
        """Test URL building with base_url."""
        client = HTTPClient(base_url="https://api.example.com/v1")
        assert client._build_url("users") == "https://api.example.com/v1/users"
        assert client._build_url("/posts") == "https://api.example.com/v1/posts"

    @patch("src.http.client.httpx.get")
    def test_get_success(self, mock_get):
        """Test successful GET request."""
        mock_response = mock_get.return_value
        mock_response.json.return_value = {"status": "ok"}
        mock_response.raise_for_status.return_value = None

        client = HTTPClient()
        result = client.get("endpoint", params={"key": "value"})

        assert result == {"status": "ok"}
        mock_get.assert_called_once()

    @patch("src.http.client.httpx.post")
    def test_post_success(self, mock_post):
        """Test successful POST request."""
        mock_response = mock_post.return_value
        mock_response.json.return_value = {"created": True}
        mock_response.raise_for_status.return_value = None

        client = HTTPClient()
        result = client.post("endpoint", json={"data": "test"})

        assert result == {"created": True}
        mock_post.assert_called_once()


class TestFetchFunctions:
    """Tests for standalone fetch functions."""

    @patch("src.http.client.httpx.get")
    def test_fetch(self, mock_get):
        """Test simple fetch function."""
        mock_response = mock_get.return_value
        mock_response.json.return_value = {"result": "success"}

        result = fetch("https://example.com/api")

        assert result == {"result": "success"}

    # Note: async tests require more complex mocking setup
    # These are integration-tested rather than unit-tested
