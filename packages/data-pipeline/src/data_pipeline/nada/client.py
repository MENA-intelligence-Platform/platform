"""NADA API client — World Bank Microdata Library."""

import os
from pathlib import Path
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

_DEFAULT_BASE_URL = "https://microdata.worldbank.org/index.php/api"


class NadaClient:
    """
    Thin async-friendly client for the NADA microdata catalog API.
    Auth via NADA_API_KEY env var or constructor argument.
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = _DEFAULT_BASE_URL,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key or os.environ.get("NADA_API_KEY", "")
        self._base_url = base_url.rstrip("/")
        self._client = httpx.Client(
            headers={"API-KEY": self._api_key} if self._api_key else {},
            timeout=timeout,
        )

    # ── Catalog ────────────────────────────────────────────────────────────

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def search_catalog(
        self,
        keyword: str = "",
        country: str = "",
        year_from: int | None = None,
        year_to: int | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {
            "ps": page_size,
            "page": page,
        }
        if keyword:
            params["sk"] = keyword
        if country:
            params["country"] = country
        if year_from:
            params["from"] = year_from
        if year_to:
            params["to"] = year_to

        resp = self._client.get(f"{self._base_url}/catalog/search", params=params)
        resp.raise_for_status()
        return resp.json()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def get_dataset_metadata(self, catalog_id: str) -> dict[str, Any]:
        resp = self._client.get(f"{self._base_url}/catalog/{catalog_id}")
        resp.raise_for_status()
        return resp.json()

    # ── DDI ────────────────────────────────────────────────────────────────

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    def get_ddi(self, catalog_id: str) -> bytes:
        """Return raw DDI XML bytes."""
        resp = self._client.get(f"{self._base_url}/catalog/{catalog_id}/ddi")
        resp.raise_for_status()
        return resp.content

    # ── Download ───────────────────────────────────────────────────────────

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=30))
    def download_data(
        self,
        catalog_id: str,
        file_id: str,
        dest_dir: Path,
    ) -> Path:
        """
        Download a data file to dest_dir. Returns the saved path.
        Requires a valid NADA_API_KEY with download rights for the dataset.
        """
        dest_dir.mkdir(parents=True, exist_ok=True)
        resp = self._client.get(
            f"{self._base_url}/catalog/{catalog_id}/data_files/{file_id}/download",
            follow_redirects=True,
        )
        resp.raise_for_status()

        content_disp = resp.headers.get("content-disposition", "")
        filename = file_id
        if "filename=" in content_disp:
            filename = content_disp.split("filename=")[-1].strip('"')

        dest = dest_dir / filename
        dest.write_bytes(resp.content)
        return dest

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "NadaClient":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
