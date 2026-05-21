import re
from urllib.parse import urlparse, parse_qs

from bs4 import BeautifulSoup, NavigableString, Tag

from app.models.article import Article, Heading, Image, Link


DRIVE_HOSTS = {"drive.google.com", "docs.google.com", "lh3.googleusercontent.com"}

_DRIVE_FILE_RE = re.compile(r"/file/d/([a-zA-Z0-9_-]+)")
_IMAGE_MARKER_RE = re.compile(r"^\s*IMAGE\s+\d+\s*$", re.IGNORECASE)
_ALT_TAG_RE = re.compile(
    r'alt\s*tag\s*[:\-]\s*[\u201c\u201d"\'`]?([^"\u201c\u201d\'`\n]+)[\u201c\u201d"\'`]?',
    re.IGNORECASE,
)
_META_LINE_RE = re.compile(r"\s*Meta\s+(Title|Description)\s*:", re.IGNORECASE)


class ArticleParser:
    def __init__(self, client_domain: str):
        self._client_domain = client_domain.lower().lstrip("www.")

    def parse(self, html: str) -> Article:
        soup = BeautifulSoup(html, "lxml")

        for tag in soup.find_all(True):
            for attr in ("class", "style", "id"):
                tag.attrs.pop(attr, None)

        body = soup.body or soup
        self._normalise_dom(body)

        meta_title = self._extract_meta(body, "Meta Title")
        meta_description = self._extract_meta(body, "Meta Description")

        headings = [
            Heading(level=int(h.name[1]), text=h.get_text(" ", strip=True))
            for h in body.find_all(re.compile(r"^h[1-6]$"))
            if h.get_text(strip=True)
        ]
        article_title = headings[0].text if headings else ""

        images = self._extract_images(body)
        image_urls = {img.src for img in images}
        links = self._extract_links(body, image_urls)
        body_html = self._build_clean_body(body, images)
        body_text = BeautifulSoup(body_html, "lxml").get_text(" ", strip=True)

        return Article(
            meta_title=meta_title,
            meta_description=meta_description,
            article_title=article_title,
            body_html=body_html,
            body_text=body_text,
            headings=headings,
            images=images,
            links=links,
        )

    def _normalise_dom(self, body: Tag) -> None:
        for a in body.find_all("a"):
            a["href"] = _unwrap_google_redirect(a.get("href", ""))

        for span in body.find_all("span"):
            span.unwrap()

        for a in list(body.find_all("a")):
            if not a.parent:
                continue
            nxt = a.next_sibling
            while isinstance(nxt, NavigableString) and not nxt.strip():
                nxt = nxt.next_sibling
            if isinstance(nxt, Tag) and nxt.name == "a" and nxt.get("href") == a.get("href"):
                for child in list(nxt.children):
                    a.append(child)
                nxt.decompose()

    def _extract_meta(self, body: Tag, label: str) -> str:
        pattern = re.compile(rf"\b{re.escape(label)}\s*:\s*(.+)", re.IGNORECASE)
        for el in body.find_all(["p", "div"]):
            text = el.get_text(" ", strip=True)
            m = pattern.match(text)
            if m:
                return m.group(1).strip()
        return ""

    def _extract_images(self, body: Tag) -> list[Image]:
        images: list[Image] = []
        for a in body.find_all("a"):
            text = a.get_text(strip=True)
            if not _IMAGE_MARKER_RE.match(text):
                continue
            href = a.get("href", "")
            block = a
            for _ in range(6):
                if block.parent is None:
                    break
                block = block.parent
                if block.name in {"p", "div", "li", "td"}:
                    break
            block_text = block.get_text(" ", strip=True) if block else ""
            alt = ""
            m = _ALT_TAG_RE.search(block_text)
            if m:
                alt = m.group(1).strip().strip("\"'\u201c\u201d\u2018\u2019`")
            file_id = None
            fm = _DRIVE_FILE_RE.search(href)
            if fm:
                file_id = fm.group(1)
            direct_url = (
                f"https://drive.google.com/uc?export=view&id={file_id}"
                if file_id else href
            )
            images.append(Image(
                src=href,
                direct_url=direct_url,
                alt=alt,
                drive_file_id=file_id,
            ))
        return images

    def _extract_links(self, body: Tag, image_urls: set[str]) -> list[Link]:
        out: list[Link] = []
        seen: set[tuple[str, str]] = set()
        for a in body.find_all("a"):
            href = a.get("href", "")
            text = a.get_text(" ", strip=True)
            if not href or not text:
                continue
            if _IMAGE_MARKER_RE.match(text):
                continue
            if href in image_urls:
                continue
            key = (href, text)
            if key in seen:
                continue
            seen.add(key)
            domain = _domain_of(href)
            out.append(Link(
                href=href,
                text=text,
                is_product=(domain == self._client_domain),
                is_external=(domain != self._client_domain and bool(domain)),
            ))
        return out

    def _build_clean_body(self, body: Tag, images: list[Image]) -> str:
        by_file_id = {img.drive_file_id: img for img in images if img.drive_file_id}

        parts: list[str] = []
        for el in body.children:
            if not isinstance(el, Tag):
                continue

            text = el.get_text(" ", strip=True)
            if not text and not el.find("img") and not el.find("a"):
                continue

            if _META_LINE_RE.match(text):
                continue

            a = el.find("a")
            if a and _IMAGE_MARKER_RE.match(a.get_text(strip=True)):
                href = a.get("href", "")
                fm = _DRIVE_FILE_RE.search(href)
                file_id = fm.group(1) if fm else None
                img_meta = by_file_id.get(file_id)
                if img_meta:
                    parts.append(
                        f'<p><img src="{img_meta.direct_url}" '
                        f'alt="{_html_escape(img_meta.alt)}" loading="lazy" /></p>'
                    )
                continue

            parts.append(str(el))

        return "\n".join(p for p in parts if p.strip())


def _unwrap_google_redirect(href: str) -> str:
    try:
        p = urlparse(href)
        if p.netloc.endswith("google.com") and p.path == "/url":
            q = parse_qs(p.query).get("q", [])
            if q:
                return q[0]
    except Exception:
        pass
    return href


def _domain_of(url: str) -> str:
    try:
        netloc = urlparse(url).netloc.lower()
        return netloc[4:] if netloc.startswith("www.") else netloc
    except Exception:
        return ""


def _html_escape(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;")
             .replace(">", "&gt;").replace('"', "&quot;"))