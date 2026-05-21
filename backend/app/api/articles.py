from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import Settings, get_settings
from app.schemas.article import ExtractRequest, ExtractResponse
from app.services.doc_fetcher import (
    DocFetchError,
    DocNotFoundError,
    DocNotPublicError,
    GoogleDocFetcher,
)
from app.services.image_verifier import DriveImageVerifier
from app.services.parser import ArticleParser
from app.services.qa import run_all_checks
from app.models.article import Article
from app.schemas.article import (
    ExtractRequest,
    ExtractResponse,
    PublishRequest,
    PublishResponse,
)
from app.services.publisher import Publisher, UnsupportedPlatformError

router = APIRouter(prefix="/articles", tags=["articles"])


@router.post("/extract", response_model=ExtractResponse)
async def extract_article(
    payload: ExtractRequest,
    settings: Settings = Depends(get_settings),
) -> ExtractResponse:
    client_domain = payload.client_domain or settings.default_client_domain

    try:
        html = await GoogleDocFetcher(settings).fetch_html(payload.doc_id)
    except DocNotFoundError as e:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(e))
    except DocNotPublicError as e:
        raise HTTPException(status.HTTP_403_FORBIDDEN, str(e))
    except DocFetchError as e:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, str(e))

    article = ArticleParser(client_domain=client_domain).parse(html)
    await DriveImageVerifier(settings).verify(article.images)
    checks = run_all_checks(article)

    return ExtractResponse(
        doc_id=payload.doc_id,
        client_domain=client_domain,
        article=article,
        checks=checks,
    )

@router.post("/publish", response_model=PublishResponse)
async def publish_article(payload: PublishRequest) -> PublishResponse:
    article = Article(
        meta_title=payload.meta_title,
        meta_description=payload.meta_description,
        article_title=payload.article_title,
        body_html=payload.body_html,
        body_text="",
    )
    try:
        result = await Publisher().publish(article, payload.platform)  # type: ignore[arg-type]
    except UnsupportedPlatformError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    return PublishResponse(**result)