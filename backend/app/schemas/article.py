from pydantic import BaseModel, Field


class ExtractRequest(BaseModel):
    doc_id: str = Field(..., min_length=10, description="Google Doc ID")
    client_domain: str | None = Field(None, description="Override default client domain")


class ExtractResponse(BaseModel):
    doc_id: str
    client_domain: str
    status: str
    message: str