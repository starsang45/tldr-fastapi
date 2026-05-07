import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://localhost:5173"
TEST_URL = "https://example.com"
TEST_QUESTION = "Where do the New York Yankees play?"

def test_ingest_url(page: Page):
    # Mock API
    page.route("**/api/ingest", lambda route: route.fulfill(
        status=200,
        content_type="application/json",
        body='{"summary": "This is a test summary for example.com."}'
    ))

    page.goto(BASE_URL)
    page.fill("input.url-input >> nth=0", TEST_URL)
    page.click("button.ingest-btn")
    expect(page.locator(".modal-content")).to_be_visible(timeout=10000)
    expect(page.locator(".modal-content h2")).to_have_text("Summary")
    page.click("button.close-icon")
    expect(page.locator(".modal-content")).not_to_be_visible()


def test_query(page: Page):
    # Mock API
    page.route("**/api/query", lambda route: route.fulfill(
        status=200,
        content_type="application/json",
        body='{"answer": "The Yankees play at Yankee Stadium.", "sources": ["https://example.com"], "contexts": []}'
    ))

    page.goto(BASE_URL)
    page.fill("input.url-input >> nth=1", TEST_QUESTION)
    page.click("button.query-btn")
    expect(page.locator(".answer-card")).to_be_visible(timeout=10000)
    expect(page.locator(".answer-text")).not_to_be_empty()
    expect(page.locator(".sources-list")).to_be_visible()


def test_empty_url_button_disabled(page: Page):
    page.goto(BASE_URL)
    expect(page.locator("button.ingest-btn")).to_be_disabled()


def test_empty_question_button_disabled(page: Page):
    page.goto(BASE_URL)
    expect(page.locator("button.query-btn")).to_be_disabled()