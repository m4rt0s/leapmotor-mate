"""Charges from before Mate, one typed by hand (#87) or many from a CSV (#111), each in a dialog of the Charges page.

The page is drawn again once they are in, so that every total counts them. What can go wrong is what was said getting lost on
the way: how many lines were new and how many completed a charge already here (#237), and the lines that were refused.
"""
import sqlite3

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api",
                               reason="needs playwright + `playwright install chromium`")

from web_in_a_browser import chromium, seed_database, served

HEAD = "date,energy_kwh,cost,type,odometer_km\n"


@pytest.fixture
def mate(tmp_path):
    db = tmp_path / ("leapmotor_mate" + ".db")
    seed_database(db, "LVIN0000000000001")
    with sqlite3.connect(db) as con:
        con.execute("DELETE FROM charges")
        con.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('language', 'it')")     # the page must not read the words
    pw, browser = chromium(sync_api)
    with served(tmp_path, db) as url:
        page = browser.new_page(viewport={"width": 390, "height": 844}, timezone_id="UTC")
        page.errors = []
        page.on("pageerror", lambda e: page.errors.append(str(e)))
        page.goto(f"{url}/charges")

        def charges():
            with sqlite3.connect(db) as con:
                return con.execute("SELECT energy_added_kwh, cost, odometer_km FROM charges ORDER BY started_at").fetchall()

        def upload(text):
            if not page.locator("#charge-import[open]").count():
                page.click("[data-add=charge-import]")
            page.set_input_files("#charge-import [type=file]", {"name": "c.csv", "mimeType": "text/csv", "buffer": text.encode()})
            page.click("#charge-import [type=submit]")

        page.charges, page.upload = charges, upload
        try:
            yield page
            assert page.errors == []
        finally:
            browser.close()
            pw.stop()


def _told(page):
    page.wait_for_function("document.querySelector('#charge-told').textContent")
    return page.locator("#charge-told").inner_text()


def test_a_charge_typed_by_hand_is_added_said_and_shown(mate):
    """With no charges yet, too: the first thing a new owner may do. An old one lands far down the list, so it is taken to it."""
    mate.click("[data-add=charge-add]")
    mate.fill("#ca-date", "2025-03-01")
    mate.fill("#ca-energy", "20,5")
    mate.fill("#ca-cost", "4.10")
    with mate.expect_navigation():
        mate.click("#charge-add [type=submit]")
    assert _told(mate) == "Ricarica aggiunta"
    assert mate.charges() == [(20.5, 4.1, None)]
    assert mate.locator(".charge-row[data-marked]").first.is_visible()


def test_what_is_missing_is_said_beside_its_field(mate):
    mate.click("[data-add=charge-add]")
    mate.click("#charge-add [type=submit]")
    assert mate.locator("#ca-date[aria-invalid=true]").count() == 1
    mate.fill("#ca-date", "2025-03-01")
    mate.fill("#ca-energy", "a lot")
    mate.click("#charge-add [type=submit]")
    assert mate.locator("#ca-energy[aria-invalid=true]").count() == 1
    assert mate.charges() == []


def test_a_clean_import_says_how_many_were_new_and_how_many_completed(mate):
    with mate.expect_navigation():
        mate.upload(HEAD + "2025-03-01 10:00,20,4,AC,\n")
    assert "1" in _told(mate)
    with mate.expect_navigation():
        mate.upload(HEAD + "2025-03-01 10:00,20,4,AC,12000\n2025-03-02 10:00,30,6,AC,\n")
    said = _told(mate)
    assert said.count("1") == 2, f"one added, one completed: {said!r}"
    assert mate.charges() == [(20.0, 4.0, 12000.0), (30.0, 6.0, None)]


def test_the_lines_refused_stay_on_screen_until_they_are_read(mate):
    mate.upload(HEAD + "2025-03-01,20,4,AC,\nnonsense,3,,,\n")
    mate.wait_for_selector("#import-result li")
    assert "line 3" in mate.locator("#import-result li").inner_text()
    assert len(mate.charges()) == 1
    with mate.expect_navigation():                                  # the good one is in: the page counts it once the dialog closes
        mate.click("#charge-import footer [data-sheet-close]")
    assert mate.locator(".charge-row").count() >= 1


def test_a_file_with_nothing_new_says_so_and_the_page_stays(mate):
    with mate.expect_navigation():
        mate.upload(HEAD + "2025-03-01 10:00,20,4,AC,\n")
    mate.upload(HEAD + "2025-03-01 10:00,20,4,AC,\n")
    mate.wait_for_selector("#import-result [data-import]")
    assert mate.locator("#import-result").inner_text().strip()
    assert len(mate.charges()) == 1


def test_the_page_does_not_refresh_itself_under_an_open_dialog(mate):
    mate.wait_for_timeout(300)
    mate.evaluate("lmLastInteraction = 0")
    assert mate.evaluate("lmMayReload()")
    mate.click("[data-add=charge-add]")
    mate.evaluate("lmLastInteraction = 0; document.activeElement.blur()")
    assert not mate.evaluate("lmMayReload()")
