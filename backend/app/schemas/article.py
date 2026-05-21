from pydantic import BaseModel, ConfigDict, Field


class HeadingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    level: int
    text: str


class ImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    src: str
    direct_url: str
    alt: str
    drive_file_id: str | None = None
    public: bool | None = None


class LinkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    href: str
    text: str
    is_product: bool
    is_external: bool


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    meta_title: str
    meta_description: str
    article_title: str
    body_html: str
    body_text: str
    headings: list[HeadingOut] = []
    images: list[ImageOut] = []
    links: list[LinkOut] = []


class CheckResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    key: str
    label: str
    status: str
    detail: str
    fix_hint: str = ""


class ExtractRequest(BaseModel):
    doc_id: str = Field(..., min_length=10)
    client_domain: str | None = None


class ExtractResponse(BaseModel):
    doc_id: str
    client_domain: str
    article: ArticleOut
    checks: list[CheckResultOut]

class PublishRequest(BaseModel):
    platform: str = Field(..., pattern="^(wordpress|shopify)$")
    article_title: str = Field(..., min_length=1)
    meta_title: str = Field(..., min_length=1)
    meta_description: str = Field(..., min_length=1)
    body_html: str = Field(..., min_length=1)


class PublishResponse(BaseModel):
    ok: bool
    platform: str
    post_id: int
    status: str
    payload: dict