import asyncio

import httpx

from app.core.config import Settings
from app.models.article import Image


class DriveImageVerifier:
    def __init__(self, settings: Settings, client: httpx.AsyncClient | None = None):
        self._settings = settings
        self._client = client

    async def verify(self, images: list[Image]) -> None:
        if not images:
            return
        client = self._client or httpx.AsyncClient(
            timeout=self._settings.http_timeout,
            follow_redirects=True,
        )
        owns_client = self._client is None
        try:
            await asyncio.gather(*(self._verify_one(client, img) for img in images))
        finally:
            if owns_client:
                await client.aclose()

    async def _verify_one(self, client: httpx.AsyncClient, image: Image) -> None:
        if not image.drive_file_id:
            return
        try:
            r = await client.head(image.direct_url)
            final_host = httpx.URL(str(r.url)).host
            image.public = (
                r.status_code == 200
                and "accounts.google.com" not in final_host
            )
        except httpx.HTTPError:
            image.public = None


def get_image_verifier(settings: Settings) -> DriveImageVerifier:
    return DriveImageVerifier(settings)