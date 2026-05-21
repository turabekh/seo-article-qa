import httpx
import pytest
import respx

from app.services.doc_fetcher import (
    DocFetchError,
    DocNotFoundError,
    DocNotPublicError,
    EXPORT_URL,
    GoogleDocFetcher,
)


DOC_ID = "1s0fZsDcXJtiwrqUT1fVInS6q1yCZwVKkyCEGcxUiIYY"
URL = EXPORT_URL.format(doc_id=DOC_ID)


@pytest.mark.asyncio
async def test_fetch_html_returns_body_on_200(settings):
    async with respx.mock(assert_all_called=True) as mock:
        mock.get(URL).respond(200, text="<html><body>hello</body></html>")
        fetcher = GoogleDocFetcher(settings)
        html = await fetcher.fetch_html(DOC_ID)
    assert "hello" in html


@pytest.mark.asyncio
async def test_fetch_html_raises_not_found_on_404(settings):
    async with respx.mock(assert_all_called=True) as mock:
        mock.get(URL).respond(404)
        fetcher = GoogleDocFetcher(settings)
        with pytest.raises(DocNotFoundError):
            await fetcher.fetch_html(DOC_ID)


@pytest.mark.asyncio
async def test_fetch_html_raises_not_public_on_403(settings):
    async with respx.mock(assert_all_called=True) as mock:
        mock.get(URL).respond(403)
        fetcher = GoogleDocFetcher(settings)
        with pytest.raises(DocNotPublicError):
            await fetcher.fetch_html(DOC_ID)


@pytest.mark.asyncio
async def test_fetch_html_raises_not_public_on_signin_redirect(settings):
    signin_url = "https://accounts.google.com/signin"

    async with respx.mock(assert_all_called=True) as mock:
        mock.get(URL).respond(302, headers={"Location": signin_url})
        mock.get(signin_url).respond(200, text="login page")

        fetcher = GoogleDocFetcher(settings)
        with pytest.raises(DocNotPublicError):
            await fetcher.fetch_html(DOC_ID)

@pytest.mark.asyncio
async def test_fetch_html_raises_on_timeout(settings):
    async with respx.mock(assert_all_called=True) as mock:
        mock.get(URL).side_effect = httpx.TimeoutException("slow")
        fetcher = GoogleDocFetcher(settings)
        with pytest.raises(DocFetchError):
            await fetcher.fetch_html(DOC_ID)


@pytest.mark.asyncio
async def test_fetch_html_raises_on_unexpected_status(settings):
    async with respx.mock(assert_all_called=True) as mock:
        mock.get(URL).respond(500)
        fetcher = GoogleDocFetcher(settings)
        with pytest.raises(DocFetchError):
            await fetcher.fetch_html(DOC_ID)