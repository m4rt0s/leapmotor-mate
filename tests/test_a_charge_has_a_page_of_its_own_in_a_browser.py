"""A charge opens on a page of its own, like a trip, and everything about it that can be corrected is in one form there.

The form writes nothing by itself: it sends what changed, and only that, to the routes that have always kept it. What can go
wrong is what these tests look at: a figure the reader never touched changed on the way (an estimate saved as a price paid, an
odometer cleared), a refusal that reads as a success, and typed text lost by leaving.
"""
import sqlite3

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api",
                               reason="needs playwright + `playwright install chromium`")

from web_in_a_browser import chromium, seed_database, served

MEASURED, PIECE, TYPED, RECONSTRUCTED, AWAY, UNREADABLE = 1, 2, 3, 4, 5, 6


def _add(con, cid, **values):
    row = {"id": cid, "vehicle_id": 1, "start_soc": 40, "end_soc": 60, "energy_added_kwh": 13.0, "duration_min": 120,
           "charge_type": "AC", **values}
    con.execute(f"INSERT INTO charges ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})", list(row.values()))


@pytest.fixture
def mate(tmp_path):
    db = tmp_path / ("leapmotor_mate" + ".db")
    seed_database(db, "LVIN0000000000001")
    con = sqlite3.connect(db)
    con.execute("DELETE FROM charges")
    _add(con, MEASURED, started_at="2026-09-01T10:00:00+00:00", ended_at="2026-09-01T12:00:00+00:00", location_type="HOME",
         max_power_kw=7.0, cost=3.25, latitude=44.49, longitude=11.34)
    _add(con, PIECE, started_at="2026-09-01T12:05:00+00:00", ended_at="2026-09-01T13:00:00+00:00", merged_into_id=MEASURED)
    _add(con, TYPED, started_at="2026-09-03T10:00:00+00:00", ended_at="2026-09-03T11:00:00+00:00", location_type="AC", cost=5.0,
         manual_entry=1, odometer_km=18450)
    _add(con, RECONSTRUCTED, started_at="2026-09-04T01:00:00+00:00", ended_at="2026-09-04T09:00:00+00:00", reconstructed=1)
    _add(con, AWAY, started_at="2026-09-05T10:00:00+00:00", ended_at="2026-09-05T10:30:00+00:00", location_type="FAST", charge_type="DC",
         note="<b>By the river</b>")
    _add(con, UNREADABLE, started_at="72026-03-20T10:00:00", ended_at="72026-03-20T10:00:00", location_type="AC", manual_entry=1)
    con.commit()
    con.close()
    pw, browser = chromium(sync_api)
    with served(tmp_path, db) as url:
        page = browser.new_page(viewport={"width": 390, "height": 844}, timezone_id="UTC")
        page.route("**://*.tile.openstreetmap.org/**", lambda r: r.abort())
        page.errors = []
        page.on("pageerror", lambda e: page.errors.append(str(e)))
        page.sent = []
        page.on("request", lambda r: page.sent.append((r.url.split("/api/charges/")[-1], r.post_data)) if r.method == "POST" else None)

        def open_charge(cid, form=False):
            page.goto(f"{url}/charges/{cid}")
            if form:
                page.locator("[data-charge-edit]").first.click()
                page.wait_for_selector("#charge-edit[open]")
            return page

        def row(cid):
            with sqlite3.connect(db) as c:
                c.row_factory = sqlite3.Row
                return dict(c.execute("SELECT * FROM charges WHERE id=?", (cid,)).fetchone())

        page.open_charge, page.row, page.url_of, page.db = open_charge, row, url, db
        try:
            yield page
            assert page.errors == []
        finally:
            browser.close()
            pw.stop()


def _save(page):
    with page.expect_navigation():
        page.locator("#charge-edit [type=submit]").click()


def test_every_kind_of_charge_opens_and_fits_a_phone(mate):
    for cid in (MEASURED, TYPED, RECONSTRUCTED, AWAY, UNREADABLE):
        page = mate.open_charge(cid)
        assert page.locator(".charge-page").count() == 1, cid
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), cid
    assert mate.open_charge(AWAY).locator("[data-charge-note]").inner_text() == "<b>By the river</b>"


def test_a_piece_of_a_joined_charge_opens_the_whole_one_and_a_charge_that_is_not_there_opens_the_list(mate):
    assert mate.open_charge(PIECE).locator("#pchart-1").count() == 1
    assert mate.open_charge(999).url.endswith("/charges")


def test_the_arrows_step_through_the_charges_of_the_list_in_time(mate):
    page = mate.open_charge(TYPED)
    hrefs = [a.get_attribute("href") for a in page.locator(".charge-step").all()]
    assert hrefs == [f"charges/{MEASURED}", f"charges/{RECONSTRUCTED}"], "the joined piece is not a stop"


def test_it_leads_back_to_the_page_it_was_opened_from_and_to_no_other_site(mate):
    mate.goto(f"{mate.url_of}/charges/1?back=events%3Frange%3D7d")
    assert mate.locator(".charge-nav").get_attribute("href") == "events?range=7d"
    mate.goto(f"{mate.url_of}/charges/1?back=https://example.org/")
    assert mate.locator(".charge-nav").get_attribute("href") == "charges?highlight=1"


def test_saving_a_note_sends_the_note_and_nothing_else(mate):
    page = mate.open_charge(MEASURED, form=True)
    page.fill("#ce-note", "Shade in the afternoon")
    _save(page)
    assert [path for path, _ in page.sent] == ["1/note"]
    assert page.locator("[data-charge-note]").inner_text() == "Shade in the afternoon"
    assert not page.row(MEASURED)["cost_manual"], "the estimate must not be saved as a price paid"


def test_editing_a_typed_in_charge_keeps_what_was_not_touched(mate):
    page = mate.open_charge(TYPED, form=True)
    assert page.input_value("#ce-odometer") == "18450"
    page.fill("#ce-energy", "14,5")
    _save(page)
    after = page.row(TYPED)
    assert (after["energy_added_kwh"], after["odometer_km"], after["cost"], after["location_type"]) == (14.5, 18450, 5.0, "AC")
    assert (after["start_soc"], after["end_soc"], after["started_at"][:16]) == (40, 60, "2026-09-03T10:00")


def test_a_wrong_number_is_said_beside_its_field_and_nothing_is_sent(mate):
    page = mate.open_charge(MEASURED, form=True)
    page.fill("#ce-cost", "18,45€")
    page.locator("#charge-edit [type=submit]").click()
    assert page.locator("#ce-cost").get_attribute("aria-invalid") == "true"
    assert page.locator("#ce-cost-bad").inner_text()
    assert page.evaluate("document.activeElement.id") == "ce-cost"
    assert page.sent == []


def test_what_a_route_refuses_is_said_in_the_form_which_stays_open(mate):
    page = mate.open_charge(RECONSTRUCTED, form=True)
    page.fill("#ce-start", "2026-09-01T01:00")
    page.locator("#charge-edit [type=submit]").click()
    page.wait_for_function("document.querySelector('#charge-edit .sheet-error').textContent.length > 5")
    assert page.locator("#charge-edit[open]").count() == 1
    assert page.input_value("#ce-start") == "2026-09-01T01:00", "what was typed is still there to be corrected"
    assert page.row(RECONSTRUCTED)["started_at"].startswith("2026-09-04T01:00")


def test_leaving_with_something_typed_asks_once(mate):
    page = mate.open_charge(MEASURED, form=True)
    page.fill("#ce-note", "half a though")
    page.locator("#charge-edit footer [data-sheet-close]").click()
    assert page.locator("#charge-edit[open]").count() == 1 and page.locator(".sheet-error").inner_text()
    page.locator("#charge-edit footer [data-sheet-close]").click()
    assert page.locator("#charge-edit[open]").count() == 0
    page.locator("[data-charge-edit]").first.click()
    page.keyboard.press("Escape")
    assert page.locator("#charge-edit[open]").count() == 0, "untouched, it closes at once"
    assert page.sent == []


def test_a_charge_with_no_type_asks_for_it_and_the_fields_follow_the_type(mate):
    page = mate.open_charge(RECONSTRUCTED)
    page.locator("[data-charge-edit=type]").click()
    assert page.evaluate("document.activeElement.name") == "type"
    assert page.locator("#ce-station").is_visible() and not page.locator("[name=free]").is_visible()
    page.locator("[name=type][value=HOME]").check(force=True)
    assert page.locator("[name=free]").is_visible() and not page.locator("#ce-station").is_visible()
    _save(page)
    assert page.row(RECONSTRUCTED)["location_type"] == "HOME"
    assert page.locator("[data-charge-edit=type]").count() == 0


def test_a_reading_of_the_wallbox_counts_from_the_moment_the_type_becomes_home(mate):
    """Whether there is a meter is known before the type is: asked of the saved type, a charge just named a home one was told
    that the wallbox had not measured it."""
    with sqlite3.connect(mate.db) as con:
        con.execute("UPDATE charges SET ac_energy_kwh=14.87 WHERE id=?", (RECONSTRUCTED,))
        con.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('cost_modes', '{\"HOME\": \"solar_manual\"}')")
    page = mate.open_charge(RECONSTRUCTED, form=True)
    page.check("[name=type][value=HOME]", force=True)
    assert page.locator("#ce-solar").is_visible() and page.locator("#ce-gross").is_hidden()
    page.check("[name=type][value=FAST]", force=True)
    assert page.locator("#ce-solar").is_hidden() and page.locator("#ce-gross").is_visible()


def test_a_charge_that_cost_nothing_still_says_its_rate(mate):
    with sqlite3.connect(mate.db) as con:
        con.execute("UPDATE charges SET cost=0 WHERE id=?", (AWAY,))
    assert "/kWh" in mate.open_charge(AWAY).locator(".charge-figures-main").inner_text()
