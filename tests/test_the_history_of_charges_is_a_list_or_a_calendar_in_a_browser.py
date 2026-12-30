"""The history on the Charges page: a list to search or a calendar, and every charge in either leads to its own page.

The list is drawn a part at a time, so what can go wrong is a day cut in two by the end of a part (its total would be a
piece of the day's), a total that counts only the part on screen, and a next part that forgets the filters.
"""
import sqlite3

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api",
                               reason="needs playwright + `playwright install chromium`")

from web_in_a_browser import chromium, seed_database, served

UNREADABLE = 90
NOTED = 1                      # the oldest of the dated ones
STATION = (45.0703, 7.6869)


@pytest.fixture
def mate(tmp_path):
    """Forty charges, two a day but for the day the end of the first part falls on, which has four, and one with a date nobody
    can read (#451)."""
    db = tmp_path / ("leapmotor_mate" + ".db")
    seed_database(db, "LVIN0000000000001")
    con = sqlite3.connect(db)
    con.execute("DELETE FROM charges")
    add = ("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, energy_added_kwh, cost, location_type,"
           " charge_type, note, manual_entry, latitude, longitude, location_name) VALUES (?, 1, ?, ?, 40, 60, 10, 2, 'AC', 'AC', ?, ?, ?, ?, ?)")
    # Newest first: days of two until the 22nd charge, then a day of four, then days of two again.
    days = [2] * 11 + [4] + [2] * 7
    cid, day = 40, 28
    for n in days:
        for hour in range(n):
            at = f"2026-09-{day:02d}T{20 - hour:02d}"
            here = (*STATION, "Corso Francia") if cid <= 6 else (None, None, None)
            con.execute(add, (cid, f"{at}:00:00+00:00", f"{at}:30:00+00:00", "by the river" if cid == NOTED else None, 0, *here))
            cid -= 1
        day -= 1
    assert cid == 0
    con.execute(add, (UNREADABLE, "72026-03-20T10:00:00", "72026-03-20T10:00:00", None, 1, None, None, None))
    con.commit()
    con.close()
    pw, browser = chromium(sync_api)
    with served(tmp_path, db) as url:
        page = browser.new_page(viewport={"width": 1280, "height": 900}, timezone_id="UTC")
        page.route("**://*.tile.openstreetmap.org/**", lambda r: r.abort())
        page.errors, page.url_of, page.db = [], url, db
        page.on("pageerror", lambda e: page.errors.append(str(e)))
        try:
            yield page
            assert page.errors == []
        finally:
            browser.close()
            pw.stop()


ROWS = "#charges-list .charge-row"


def _all(page):
    """Scrolls until the list asks for no more."""
    while page.locator("#charges-list [hx-get]").count():
        with page.expect_response("**/api/charges/search?*"):
            page.locator("#charges-list [hx-get]").scroll_into_view_if_needed()
        page.wait_for_timeout(150)


def test_a_day_is_never_cut_by_the_end_of_a_part(mate):
    mate.goto(f"{mate.url_of}/charges")
    assert mate.locator(ROWS).count() == 1 + 22 + 4, "25, and the rest of the last one's day"
    first = mate.locator(".charge-day h3").all_inner_texts()
    _all(mate)
    assert mate.locator(ROWS).count() == 41
    headings = mate.locator(".charge-day h3").all_inner_texts()
    assert headings[:len(first)] == first
    assert len(headings) == len(set(headings)), "a day is in two places"
    ids = [r.get_attribute("data-charge-id") for r in mate.locator(ROWS).all()]
    assert len(set(ids)) == 41, "a charge is there twice"


def test_a_row_leads_to_its_charge_and_back_to_the_list_with_the_charge_marked(mate):
    mate.goto(f"{mate.url_of}/charges")
    mate.locator(f"{ROWS}[data-charge-id='38']").click()
    mate.wait_for_url("**/charges/38")
    mate.locator(".charge-nav").first.click()
    mate.wait_for_url("**/charges?highlight=38")
    assert mate.locator(f"{ROWS}[data-charge-id='38'][data-marked]").is_visible()


def test_a_charge_beyond_the_first_part_is_marked_in_the_calendar(mate):
    mate.goto(f"{mate.url_of}/charges?highlight={NOTED}")
    mate.wait_for_selector(f"#charges-calendar-month-wrap [data-charge-id='{NOTED}'][data-marked]")
    assert mate.locator("#charges-list").is_hidden()


def test_the_view_chosen_is_remembered_and_a_link_to_a_charge_does_not_change_it(mate):
    mate.goto(f"{mate.url_of}/charges")
    mate.click("[data-show=calendar]")
    mate.reload()
    assert mate.locator("#charges-calendar-month-wrap").is_visible()
    mate.click("[data-show=list]")
    mate.goto(f"{mate.url_of}/charges?highlight={NOTED}")
    mate.goto(f"{mate.url_of}/charges")
    assert mate.locator("#charges-list").is_visible()


def test_the_total_is_of_every_match_not_of_the_part_on_screen(mate):
    mate.goto(f"{mate.url_of}/charges")
    mate.click("[data-charges-filters]")
    with mate.expect_response("**/api/charges/search?*"):
        mate.fill("[name=date_from]", "2026-09-01")
        mate.locator("[name=date_from]").dispatch_event("change")
    mate.wait_for_selector("[data-charges-clear]")
    head = mate.locator("#charges-list > div").first.inner_text()
    assert "40" in head and "400" in head and "80" in head, head      # sessions, kWh, money
    assert mate.locator(ROWS).count() < 40


def test_the_next_part_keeps_the_filters(mate):
    mate.goto(f"{mate.url_of}/charges")
    mate.click("[data-charges-filters]")
    with mate.expect_response("**/api/charges/search?*"):
        mate.fill("[name=date_to]", "2026-09-27")
        mate.locator("[name=date_to]").dispatch_event("change")
    mate.wait_for_selector("[data-charges-clear]")
    _all(mate)
    ids = {r.get_attribute("data-charge-id") for r in mate.locator(ROWS).all()}
    assert ids == {str(i) for i in range(1, 39)}, "the last day, and the undated one, are outside the dates"


def test_a_search_is_cleared_in_one_click(mate):
    mate.goto(f"{mate.url_of}/charges")
    mate.fill("#charges-search-q", "river")
    mate.wait_for_selector("[data-charges-clear]")
    assert mate.locator(ROWS).count() == 1
    mate.click("[data-charges-clear]")
    mate.wait_for_function("document.querySelectorAll('#charges-list .charge-row').length > 20")
    assert mate.input_value("#charges-search-q") == ""


def test_a_station_stays_through_a_charge_and_back(mate):
    import urllib.parse
    mate.goto(f"{mate.url_of}/charges?station={urllib.parse.quote('%.3f,%.3f' % STATION)}")
    ids = {r.get_attribute("data-charge-id") for r in mate.locator(ROWS).all()}
    assert ids == {"1", "2", "3", "4", "5", "6"}
    mate.locator(f"{ROWS}[data-charge-id='4']").click()
    mate.wait_for_url("**/charges/4?station=*")
    mate.locator(".charge-nav").first.click()
    mate.wait_for_url("**/charges?highlight=4&station=*")
    assert {r.get_attribute("data-charge-id") for r in mate.locator(ROWS).all()} == ids


def test_a_charge_with_an_unreadable_date_is_in_both_views_and_can_be_put_right(mate):
    """#451: it belongs to no day, so a view by days could lose it for good."""
    mate.goto(f"{mate.url_of}/charges")
    assert mate.locator(f"#charges-calendar-month-wrap [data-charge-id='{UNREADABLE}']").count() == 1
    mate.locator(f"{ROWS}[data-charge-id='{UNREADABLE}']").click()
    mate.wait_for_url(f"**/charges/{UNREADABLE}")
    mate.locator("[data-charge-edit]").first.click()
    mate.fill("#ce-start", "2026-03-20T10:00")
    with mate.expect_navigation():
        mate.locator("#charge-edit [type=submit]").click()
    with sqlite3.connect(mate.db) as con:
        assert con.execute("SELECT started_at FROM charges WHERE id=?", (UNREADABLE,)).fetchone()[0].startswith("2026-03-20T")


def test_a_charge_with_an_unreadable_date_can_be_deleted(mate):
    mate.goto(f"{mate.url_of}/charges/{UNREADABLE}")
    mate.locator(f"[hx-delete='api/charges/{UNREADABLE}']").click()
    with mate.expect_navigation():
        mate.click("#mate-confirm-yes")
    assert mate.locator(f"[data-charge-id='{UNREADABLE}']").count() == 0


def test_joining_two_charges_from_the_later_ones_page_opens_the_whole_one(mate):
    """The earlier becomes the parent, so the page that is open is the absorbed one's."""
    with sqlite3.connect(mate.db) as con:
        con.execute("UPDATE charges SET ended_at='2026-09-28T19:58:00+00:00', end_soc=40 WHERE id=39")      # two minutes before the next, which goes on from there
    mate.goto(f"{mate.url_of}/charges/40")
    mate.locator("[hx-get*='merge-preview']").click()
    with mate.expect_navigation():
        mate.locator("#charge-merge-modal [hx-post*='charges/merge']").click()
    assert mate.locator("[hx-post*='unmerge?parent=39']").count() == 1
