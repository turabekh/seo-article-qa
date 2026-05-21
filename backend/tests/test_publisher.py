import pytest

from app.models.article import Article
from app.services.publisher import (
    Publisher,
    UnsupportedPlatformError,
    build_shopify_payload,
    build_wordpress_payload,
)


@pytest.fixture
def article():
    return Article(
        meta_title="Best Leather Dog Collars: Pamper Your Pooch In Style",
        meta_description="Discover premium leather dog collars for your furry friend.",
        article_title="Best Leather Dog Collars",
        body_html="<h1>Best Leather Dog Collars</h1><p>Hello.</p>",
        body_text="Best Leather Dog Collars Hello.",
    )


def test_wordpress_payload_shape(article):
    p = build_wordpress_payload(article)
    assert p["title"] == article.article_title
    assert p["content"] == article.body_html
    assert p["status"] == "draft"
    assert p["meta"]["_yoast_wpseo_title"] == article.meta_title
    assert p["meta"]["_yoast_wpseo_metadesc"] == article.meta_description


def test_shopify_payload_shape(article):
    p = build_shopify_payload(article, blog_id=42)
    inner = p["article"]
    assert inner["title"] == article.article_title
    assert inner["body_html"] == article.body_html
    assert inner["published"] is False
    assert inner["blog_id"] == 42
    keys = {m["key"]: m["value"] for m in inner["metafields"]}
    assert keys["title_tag"] == article.meta_title
    assert keys["description_tag"] == article.meta_description


def test_publisher_build_payload_dispatches_by_platform(article):
    pub = Publisher()
    assert "meta" in pub.build_payload(article, "wordpress")
    assert "article" in pub.build_payload(article, "shopify")


def test_publisher_build_payload_rejects_unknown_platform(article):
    with pytest.raises(UnsupportedPlatformError):
        Publisher().build_payload(article, "tumblr")


@pytest.mark.asyncio
async def test_publisher_publish_returns_fake_response(article):
    result = await Publisher().publish(article, "wordpress")
    assert result["ok"] is True
    assert result["platform"] == "wordpress"
    assert isinstance(result["post_id"], int)
    assert result["status"] == "draft"
    assert result["payload"]["meta"]["_yoast_wpseo_title"] == article.meta_title