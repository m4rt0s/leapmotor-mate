"""The scheduled charge's target is set on the battery's own bar, and sent when the handle is let go.

There is no button to press after, so what the page says has to be right by itself: the new limit once the car took it,
the old one again when it did not, and never a limit nobody has reported.
"""
import sqlite3

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api",
                               reason="needs playwright + `playwright install chromium`")

from web_in_a_browser import chromium, seed_database, served

VIN = "LVIN0000000000001"
TOOK = '<span data-ok="{}" style="color:var(--green)">✓</span>'
REFUSED = '<span style="color:var(--red)">✗ The car said no</span>'


@pytest.fixture
def mate(tmp_path):
    db = tmp_path / ("leapmotor_mate" + ".db")
    seed_database(db, VIN)
    pw, browser = chromium(sync_api)
    with served(tmp_path, db) as url:
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.errors, page.asked = [], []
        page.on("pageerror", lambda e: page.errors.append(str(e)))

        def open_with(plan, answer=lambda percent: TOOK.format(percent)):
            def limit(route):
                percent = route.request.post_data.split("percent=")[1]
                page.asked.append(percent)
                route.fulfill(status=200, content_type="text/html", body=answer(percent))
            page.route("**/api/charge-plan", lambda r: r.fulfill(json=plan))
            page.route("**/api/charge-limit", limit)
            page.goto(f"{url}/charges")
            return page
        page.open_with = open_with
        try:
            yield page
            assert page.errors == []
        finally:
            browser.close()
            pw.stop()


def _says(page, text):
    page.wait_for_function("t => document.querySelector('#cl-now').textContent === t", arg=text)


def test_it_shows_the_cars_limit_and_moves_by_one(mate):
    page = mate.open_with({"charge_limit_percent": 80})
    _says(page, "80%")
    page.focus("#cl-input")
    page.keyboard.press("ArrowRight")
    _says(page, "81%")
    page.wait_for_function("document.querySelector('#cl-said').textContent === 'Saved'")
    assert mate.asked == ["81"]


def test_the_keys_held_down_send_one_command(mate):
    page = mate.open_with({"charge_limit_percent": 80})
    _says(page, "80%")
    page.focus("#cl-input")
    for _ in range(6):
        page.keyboard.press("ArrowRight")
    page.wait_for_function("document.querySelector('#cl-said').textContent === 'Saved'")
    assert mate.asked == ["86"]


def test_a_refusal_is_said_and_the_handle_goes_back(mate):
    page = mate.open_with({"charge_limit_percent": 80}, lambda _: REFUSED)
    _says(page, "80%")
    page.focus("#cl-input")
    page.keyboard.press("End")
    page.wait_for_function("document.querySelector('#cl-result').checkVisibility()")
    assert "The car said no" in page.inner_text("#cl-result")
    assert (page.input_value("#cl-input"), page.inner_text("#cl-now")) == ("80", "80%")


def test_no_answer_from_mate_is_said_too(mate):
    page = mate.open_with({"charge_limit_percent": 80})
    _says(page, "80%")
    page.route("**/api/charge-limit", lambda r: r.abort())
    page.focus("#cl-input")
    page.keyboard.press("ArrowLeft")
    page.wait_for_function("document.querySelector('#cl-result').checkVisibility()")
    assert page.inner_text("#cl-result") == "Mate did not answer. Try again."
    assert page.inner_text("#cl-now") == "80%"


def test_a_limit_nobody_reported_is_not_made_up(mate):
    page = mate.open_with({})
    page.wait_for_load_state("networkidle")
    assert page.inner_text("#cl-now") == "—"
    assert page.evaluate("getComputedStyle(document.querySelector('#charge-limit')).getPropertyValue('--goal')") == "0%"
    assert mate.asked == []


def test_a_poll_of_the_battery_leaves_the_handle_where_the_hand_has_it(mate):
    page = mate.open_with({"charge_limit_percent": 80})
    _says(page, "80%")
    page.evaluate("() => { const i = document.querySelector('#cl-input'); i.value = 90; i.dispatchEvent(new Event('input', {bubbles: true})); }")
    page.evaluate("() => htmx.ajax('GET', 'api/battery-card', {source: '#battery-card-panel', target: '#battery-card-panel'})")
    page.wait_for_timeout(500)
    assert (page.input_value("#cl-input"), page.inner_text("#cl-now")) == ("90", "90%")
