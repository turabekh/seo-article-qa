import time
from typing import Literal

from app.models.article import Article


Platform = Literal["wordpress", "shopify"]


class PublishError(Exception):
    pass


class UnsupportedPlatformError(PublishError):
    pass


def build_wordpress_payload(article: Article) -> dict:
    return {
        "title": article.article_title,
        "content": article.body_html,
        "status": "draft",
        "meta": {
            "_yoast_wpseo_title": article.meta_title,
            "_yoast_wpseo_metadesc": article.meta_description,
        },
    }


def build_shopify_payload(article: Article, blog_id: int = 0) -> dict:
    return {
        "article": {
            "title": article.article_title,
            "body_html": article.body_html,
            "published": False,
            "blog_id": blog_id,
            "metafields": [
                {
                    "namespace": "global",
                    "key": "title_tag",
                    "value": article.meta_title,
                    "type": "single_line_text_field",
                },
                {
                    "namespace": "global",
                    "key": "description_tag",
                    "value": article.meta_description,
                    "type": "single_line_text_field",
                },
            ],
        }
    }


class Publisher:
    def build_payload(self, article: Article, platform: Platform) -> dict:
        if platform == "wordpress":
            return build_wordpress_payload(article)
        if platform == "shopify":
            return build_shopify_payload(article)
        raise UnsupportedPlatformError(f"Unsupported platform: {platform}")

    async def publish(self, article: Article, platform: Platform) -> dict:
        payload = self.build_payload(article, platform)
        fake_post_id = int(time.time() * 1000)
        return {
            "ok": True,
            "platform": platform,
            "post_id": fake_post_id,
            "status": "draft",
            "payload": payload,
        }


def get_publisher() -> Publisher:
    return Publisher()