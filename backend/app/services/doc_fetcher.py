import httpx

from app.core.config import Settings


class DocFetchError(Exception):
    pass


class DocNotFoundError(DocFetchError):
    pass


class DocNotPublicError(DocFetchError):
    pass


EXPORT_URL = "https://docs.google.com/document/d/{doc_id}/export"


class GoogleDocFetcher:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None):
        self._settings = settings
        self._client = client

    async def fetch_html(self, doc_id: str) -> str:
        url = EXPORT_URL.format(doc_id=doc_id)
        params = {"format": "html"}

        client = self._client or httpx.AsyncClient(
            timeout=self._settings.http_timeout,
            follow_redirects=True,
        )
        owns_client = self._client is None

        try:
            response = await client.get(url, params=params)
        except httpx.TimeoutException as exc:
            raise DocFetchError(f"Timeout fetching doc {doc_id}") from exc
        except httpx.HTTPError as exc:
            raise DocFetchError(f"Network error fetching doc {doc_id}: {exc}") from exc
        finally:
            if owns_client:
                await client.aclose()

        if response.status_code == 404:
            raise DocNotFoundError(f"Doc {doc_id} not found")
        if response.status_code in (401, 403):
            raise DocNotPublicError(f"Doc {doc_id} is not publicly shared")
        if "accounts.google.com" in str(response.url):
            raise DocNotPublicError(f"Doc {doc_id} requires sign-in")
        if response.status_code != 200:
            raise DocFetchError(
                f"Unexpected status {response.status_code} fetching doc {doc_id}"
            )

        return response.text


def get_doc_fetcher(settings: Settings) -> GoogleDocFetcher:
    return GoogleDocFetcher(settings)