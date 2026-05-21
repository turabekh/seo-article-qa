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