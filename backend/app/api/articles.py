from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import Settings, get_settings
from app.schemas.article import ExtractRequest, ExtractResponse

router = APIRouter(prefix="/articles", tags=["articles"])


@router.post(
    "/extract",
    response_model=ExtractResponse,
    status_code=status.HTTP_200_OK,
)
async def extract_article(
    payload: ExtractRequest,
    settings: Settings = Depends(get_settings),
) -> ExtractResponse:
    client_domain = payload.client_domain or settings.default_client_domain

    return ExtractResponse(
        doc_id=payload.doc_id,
        client_domain=client_domain,
        status="stub",
        message="Extraction pipeline not yet implemented",
    )