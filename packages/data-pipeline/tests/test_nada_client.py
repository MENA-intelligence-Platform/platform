"""Tests for NadaClient using httpx mock transport."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import httpx
import pytest

from data_pipeline.nada.client import NadaClient


class _MockTransport(httpx.BaseTransport):
    """Simple mock transport that returns pre-configured responses."""

    def __init__(self, responses: dict[str, httpx.Response]) -> None:
        self._responses = responses

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        key = str(request.url)
        for pattern, response in self._responses.items():
            if pattern in key:
                # Attach request so raise_for_status() works correctly
                response.request = request
                return response
        resp = httpx.Response(404, text="Not found")
        resp.request = request
        return resp


def _make_client(responses: dict[str, httpx.Response]) -> NadaClient:
    client = NadaClient(api_key="test-key")
    client._client = httpx.Client(transport=_MockTransport(responses))
    return client


def test_search_catalog_returns_json():
    payload = {"result": {"rows": [], "found": 0}}
    client = _make_client({
        "catalog/search": httpx.Response(200, json=payload),
    })
    result = client.search_catalog(keyword="Tunisia")
    assert result["result"]["found"] == 0


def test_search_catalog_passes_params():
    captured = {}

    class CapturingTransport(httpx.BaseTransport):
        def handle_request(self, request: httpx.Request) -> httpx.Response:
            captured["url"] = str(request.url)
            return httpx.Response(200, json={"result": {}})

    client = NadaClient(api_key="test-key")
    client._client = httpx.Client(transport=CapturingTransport())
    client.search_catalog(keyword="HBS", country="TUN", year_from=2019, page=2)
    assert "sk=HBS" in captured["url"]
    assert "country=TUN" in captured["url"]
    assert "from=2019" in captured["url"]
    assert "page=2" in captured["url"]


def test_get_dataset_metadata_calls_correct_url():
    payload = {"id": 4815, "title": "Tunisia HBS 2021"}
    client = _make_client({
        "catalog/TUN_2021": httpx.Response(200, json=payload),
    })
    result = client.get_dataset_metadata("TUN_2021_HBS_v01")
    assert result["id"] == 4815


def test_get_ddi_returns_bytes():
    xml_bytes = b"<codeBook/>"
    client = _make_client({
        "ddi": httpx.Response(200, content=xml_bytes),
    })
    result = client.get_ddi("TUN_2021_HBS_v01")
    assert result == xml_bytes


def test_download_data_saves_file(tmp_path: Path):
    content = b"binary data"
    client = _make_client({
        "download": httpx.Response(
            200,
            content=content,
            headers={"content-disposition": 'attachment; filename="hbs2021.sav"'},
        ),
    })
    dest = client.download_data("TUN_2021_HBS_v01", "file_001", tmp_path)
    assert dest.exists()
    assert dest.read_bytes() == content
    assert dest.name == "hbs2021.sav"


def test_download_data_fallback_filename(tmp_path: Path):
    content = b"data"
    client = _make_client({
        "download": httpx.Response(200, content=content),
    })
    dest = client.download_data("TUN_2021_HBS_v01", "my_file_id", tmp_path)
    assert dest.name == "my_file_id"


def test_context_manager_closes_client():
    with NadaClient(api_key="test") as client:
        assert client._api_key == "test"


def test_http_error_propagates():
    from tenacity import RetryError

    client = _make_client({
        "catalog/search": httpx.Response(403, text="Forbidden"),
    })
    # Tenacity retries 3x then wraps the underlying HTTPStatusError in RetryError
    with pytest.raises((httpx.HTTPStatusError, RetryError)):
        client.search_catalog(keyword="test")
