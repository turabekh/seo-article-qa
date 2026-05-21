from pathlib import Path

import pytest

from app.services.parser import ArticleParser


FIXTURE = Path(__file__).parent / "fixtures" / "sample_doc.html"


@pytest.fixture
def article():
    html = FIXTURE.read_text()
    return ArticleParser(client_domain="andar.com").parse(html)


def test_extracts_meta_title(article):
    assert article.meta_title == "Best Leather Dog Collars"


def test_extracts_meta_description(article):
    assert "premium leather dog collars" in article.meta_description


def test_extracts_article_title_from_first_h1(article):
    assert article.article_title == "Best Leather Dog Collars"


def test_detects_all_headings_including_stray_h1(article):
    levels = [h.level for h in article.headings]
    assert levels.count(1) == 2
    assert 2 in levels


def test_extracts_images_with_drive_file_id(article):
    assert len(article.images) == 2
    assert article.images[0].drive_file_id == "ABC123"
    assert article.images[1].drive_file_id == "XYZ789"


def test_extracts_image_alt_text(article):
    assert article.images[0].alt == "leather collar"
    assert article.images[1].alt == "collar closeup"


def test_builds_direct_drive_view_url(article):
    assert "uc?export=view&id=ABC123" in article.images[0].direct_url


def test_merges_split_anchors_into_single_link(article):
    dog_collar_links = [l for l in article.links if "dog-collar" in l.href]
    assert len(dog_collar_links) == 1
    assert dog_collar_links[0].text == "The Dog Collar"


def test_classifies_product_vs_external_links(article):
    product = [l for l in article.links if l.is_product]
    external = [l for l in article.links if l.is_external]
    assert len(product) == 2
    assert len(external) == 1
    assert external[0].href == "https://example.com/leather"


def test_unwraps_google_redirect_urls(article):
    for link in article.links:
        assert "google.com/url" not in link.href


def test_clean_body_strips_meta_lines(article):
    assert "Meta Title:" not in article.body_html
    assert "Meta Description:" not in article.body_html


def test_clean_body_replaces_image_markers_with_img_tags(article):
    assert "IMAGE 1" not in article.body_html
    assert '<img src="https://drive.google.com/uc?export=view&id=ABC123"' in article.body_html
    assert 'alt="leather collar"' in article.body_html


def test_clean_body_unwraps_spans(article):
    assert "<span>" not in article.body_html


def test_body_text_is_plain_text(article):
    assert "<" not in article.body_text
    assert "Welcome to our guide" in article.body_text