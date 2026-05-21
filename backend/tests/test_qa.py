import pytest

from app.models.article import Article, Heading, Image, Link
from app.services.qa import (
    check_alt_tags,
    check_heading_structure,
    check_image_count,
    check_images_on_drive,
    check_images_public,
    check_meta_description,
    check_meta_title,
    check_product_links,
    check_word_count,
    run_all_checks,
)


def test_meta_title_pass():
    assert check_meta_title("A nicely sized title for testing purposes here").status == "pass"


def test_meta_title_empty_fails():
    assert check_meta_title("").status == "fail"


def test_meta_title_too_short_warns():
    assert check_meta_title("short").status == "warn"


def test_meta_title_too_long_warns():
    assert check_meta_title("x" * 100).status == "warn"


def test_meta_description_pass():
    assert check_meta_description("x" * 120).status == "pass"


def test_meta_description_empty_fails():
    assert check_meta_description("").status == "fail"


def test_meta_description_too_long_warns():
    assert check_meta_description("x" * 200).status == "warn"


def test_heading_structure_pass():
    headings = [Heading(1, "t"), Heading(2, "s"), Heading(3, "ss")]
    assert check_heading_structure(headings).status == "pass"


def test_heading_structure_multiple_h1_fails():
    headings = [Heading(1, "a"), Heading(1, "b")]
    assert check_heading_structure(headings).status == "fail"


def test_heading_structure_skip_levels_fails():
    headings = [Heading(1, "t"), Heading(3, "s")]
    assert check_heading_structure(headings).status == "fail"


def test_word_count_pass():
    assert check_word_count("word " * 1000).status == "pass"


def test_word_count_warn_under_threshold():
    assert check_word_count("word " * 500).status == "warn"


def test_word_count_thin_warns():
    assert check_word_count("word " * 100).status == "warn"


def test_image_count_pass():
    imgs = [Image(src="", direct_url="", alt="", public=True) for _ in range(3)]
    assert check_image_count(imgs).status == "pass"


def test_image_count_too_few_fails():
    imgs = [Image(src="", direct_url="", alt="", public=True)]
    assert check_image_count(imgs).status == "fail"


def test_image_count_too_many_warns():
    imgs = [Image(src="", direct_url="", alt="", public=True) for _ in range(20)]
    assert check_image_count(imgs).status == "warn"


def test_images_on_drive_pass():
    imgs = [Image(src="https://drive.google.com/file/d/1/view",
                  direct_url="", alt="", drive_file_id="1")]
    assert check_images_on_drive(imgs).status == "pass"


def test_images_off_drive_fails():
    imgs = [Image(src="https://cdn.example.com/img.png",
                  direct_url="", alt="", drive_file_id=None)]
    assert check_images_on_drive(imgs).status == "fail"


def test_images_public_pass():
    imgs = [Image(src="", direct_url="", alt="", public=True)]
    assert check_images_public(imgs).status == "pass"


def test_images_public_private_fails():
    imgs = [Image(src="", direct_url="", alt="", public=False)]
    assert check_images_public(imgs).status == "fail"


def test_images_public_unknown_warns():
    imgs = [Image(src="", direct_url="", alt="", public=None)]
    assert check_images_public(imgs).status == "warn"


def test_alt_tags_pass():
    imgs = [Image(src="", direct_url="", alt="something")]
    assert check_alt_tags(imgs).status == "pass"


def test_alt_tags_missing_fails():
    imgs = [Image(src="", direct_url="", alt="")]
    assert check_alt_tags(imgs).status == "fail"


def test_product_links_pass():
    links = [Link(href="", text="", is_product=True) for _ in range(5)]
    assert check_product_links(links).status == "pass"


def test_product_links_too_few_fails():
    links = [Link(href="", text="", is_product=True)]
    assert check_product_links(links).status == "fail"


def test_product_links_too_many_warns():
    links = [Link(href="", text="", is_product=True) for _ in range(20)]
    assert check_product_links(links).status == "warn"


def test_run_all_checks_returns_one_per_rule():
    article = Article(
        meta_title="A meta title that fits inside the SERP range",
        meta_description="A long enough meta description for SEO purposes " + ("x " * 40),
        article_title="Title",
        body_html="<p>body</p>",
        body_text="word " * 1000,
        headings=[Heading(1, "Title"), Heading(2, "Sub")],
        images=[
            Image(src="https://drive.google.com/file/d/1/view",
                  direct_url="x", alt="a", drive_file_id="1", public=True),
            Image(src="https://drive.google.com/file/d/2/view",
                  direct_url="x", alt="b", drive_file_id="2", public=True),
        ],
        links=[
            Link(href="https://andar.com/a", text="a", is_product=True, is_external=False),
            Link(href="https://andar.com/b", text="b", is_product=True, is_external=False),
        ],
    )
    results = run_all_checks(article)
    assert len(results) == 9
    keys = {r.key for r in results}
    assert keys == {
        "meta_title", "meta_desc", "heading_structure", "word_count",
        "image_count", "images_on_drive", "images_public", "alt_tags",
        "product_links",
    }