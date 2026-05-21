from dataclasses import dataclass
from urllib.parse import urlparse

from app.models.article import Article, Heading, Image, Link
from app.services.parser import DRIVE_HOSTS


IMAGE_COUNT_MIN = 2
IMAGE_COUNT_MAX = 8
PRODUCT_LINK_MIN = 2
PRODUCT_LINK_MAX = 12
META_TITLE_MIN, META_TITLE_MAX = 30, 65
META_DESC_MIN, META_DESC_MAX = 70, 160
EXPECTED_H1_COUNT = 1
WORD_COUNT_WARN = 800
WORD_COUNT_THIN = 300


@dataclass
class CheckResult:
    key: str
    label: str
    status: str
    detail: str
    fix_hint: str = ""


def run_all_checks(article: Article) -> list[CheckResult]:
    return [
        check_meta_title(article.meta_title),
        check_meta_description(article.meta_description),
        check_heading_structure(article.headings),
        check_word_count(article.body_text),
        check_image_count(article.images),
        check_images_on_drive(article.images),
        check_images_public(article.images),
        check_alt_tags(article.images),
        check_product_links(article.links),
    ]


def check_meta_title(meta_title: str) -> CheckResult:
    if not meta_title:
        return CheckResult(
            "meta_title", "Meta title", "fail",
            "Meta title is missing.",
            f"Add a meta title between {META_TITLE_MIN}-{META_TITLE_MAX} characters.",
        )
    n = len(meta_title)
    if n < META_TITLE_MIN:
        return CheckResult("meta_title", "Meta title", "warn",
                           f"Meta title is {n} chars — under {META_TITLE_MIN}.")
    if n > META_TITLE_MAX:
        return CheckResult("meta_title", "Meta title", "warn",
                           f"Meta title is {n} chars — may truncate in SERP (max {META_TITLE_MAX}).")
    return CheckResult("meta_title", "Meta title", "pass",
                       f"Meta title is {n} chars — within range.")


def check_meta_description(meta_desc: str) -> CheckResult:
    if not meta_desc:
        return CheckResult("meta_desc", "Meta description", "fail",
                           "Meta description is missing.")
    n = len(meta_desc)
    if n < META_DESC_MIN:
        return CheckResult("meta_desc", "Meta description", "warn",
                           f"Meta description is {n} chars — under {META_DESC_MIN}.")
    if n > META_DESC_MAX:
        return CheckResult("meta_desc", "Meta description", "warn",
                           f"Meta description is {n} chars — may truncate (max {META_DESC_MAX}).")
    return CheckResult("meta_desc", "Meta description", "pass",
                       f"Meta description is {n} chars — within range.")


def check_heading_structure(headings: list[Heading]) -> CheckResult:
    h1s = [h for h in headings if h.level == 1]
    issues: list[str] = []
    if len(h1s) != EXPECTED_H1_COUNT:
        issues.append(f"{len(h1s)} H1 tag(s), expected {EXPECTED_H1_COUNT}")
    prev = 0
    for h in headings:
        if prev and h.level > prev + 1:
            issues.append(f"H{prev}→H{h.level} skip at '{h.text[:40]}'")
        prev = h.level
    if issues:
        return CheckResult("heading_structure", "Heading structure", "fail",
                           "; ".join(issues),
                           "Use exactly one H1 and don't skip heading levels.")
    return CheckResult("heading_structure", "Heading structure", "pass",
                       f"Heading hierarchy is valid ({len(headings)} headings).")


def check_word_count(body_text: str) -> CheckResult:
    n = len(body_text.split())
    if n < WORD_COUNT_THIN:
        return CheckResult("word_count", "Article length", "warn",
                           f"{n} words — thin content.")
    if n < WORD_COUNT_WARN:
        return CheckResult("word_count", "Article length", "warn",
                           f"{n} words — consider expanding to {WORD_COUNT_WARN}+.")
    return CheckResult("word_count", "Article length", "pass",
                       f"{n} words — solid length for SEO.")


def check_image_count(images: list[Image]) -> CheckResult:
    n = len(images)
    if n < IMAGE_COUNT_MIN:
        return CheckResult("image_count", "Image count", "fail",
                           f"Only {n} image(s), need at least {IMAGE_COUNT_MIN}.",
                           "Add more images to break up text.")
    if n > IMAGE_COUNT_MAX:
        return CheckResult("image_count", "Image count", "warn",
                           f"{n} images — above max of {IMAGE_COUNT_MAX}.")
    return CheckResult("image_count", "Image count", "pass",
                       f"{n} image(s) — within range ({IMAGE_COUNT_MIN}-{IMAGE_COUNT_MAX}).")


def check_images_on_drive(images: list[Image]) -> CheckResult:
    off_drive = [img for img in images if not _is_drive_url(img.src)]
    if off_drive:
        return CheckResult("images_on_drive", "Images on Google Drive", "fail",
                           f"{len(off_drive)} image(s) not on Drive.",
                           "Re-upload to Drive and replace the URL.")
    return CheckResult("images_on_drive", "Images on Google Drive", "pass",
                       "All images hosted on Google Drive.")


def check_images_public(images: list[Image]) -> CheckResult:
    private = [img for img in images if img.public is False]
    unknown = [img for img in images if img.public is None]
    if private:
        return CheckResult("images_public", "Images publicly shared", "fail",
                           f"{len(private)} Drive image(s) not publicly shared.",
                           "Drive → Share → 'Anyone with the link'.")
    if unknown:
        return CheckResult("images_public", "Images publicly shared", "warn",
                           f"Sharing status unknown for {len(unknown)} image(s).")
    return CheckResult("images_public", "Images publicly shared", "pass",
                       "All Drive images are publicly accessible.")


def check_alt_tags(images: list[Image]) -> CheckResult:
    missing = [img for img in images if not (img.alt or "").strip()]
    if missing:
        return CheckResult("alt_tags", "Image alt tags", "fail",
                           f"{len(missing)} image(s) missing alt text.")
    return CheckResult("alt_tags", "Image alt tags", "pass",
                       "Every image has alt text.")


def check_product_links(links: list[Link]) -> CheckResult:
    product = [l for l in links if l.is_product]
    n = len(product)
    if n < PRODUCT_LINK_MIN:
        return CheckResult("product_links", "Product link count", "fail",
                           f"Only {n} product link(s), need at least {PRODUCT_LINK_MIN}.")
    if n > PRODUCT_LINK_MAX:
        return CheckResult("product_links", "Product link count", "warn",
                           f"{n} product links — above max of {PRODUCT_LINK_MAX}.")
    return CheckResult("product_links", "Product link count", "pass",
                       f"{n} product link(s) — within range.")


def _is_drive_url(url: str) -> bool:
    try:
        return urlparse(url).netloc.lower() in DRIVE_HOSTS
    except Exception:
        return False