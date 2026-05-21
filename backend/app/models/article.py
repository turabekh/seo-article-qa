from dataclasses import dataclass, field


@dataclass
class Image:
    src: str
    direct_url: str
    alt: str
    drive_file_id: str | None = None
    public: bool | None = None


@dataclass
class Link:
    href: str
    text: str
    is_product: bool = False
    is_external: bool = True


@dataclass
class Heading:
    level: int
    text: str


@dataclass
class Article:
    meta_title: str
    meta_description: str
    article_title: str
    body_html: str
    body_text: str
    headings: list[Heading] = field(default_factory=list)
    images: list[Image] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)