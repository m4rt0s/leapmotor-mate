"""Where a charge happened, as a browser shows it. The OpenStreetMap credit under a list of charges shows while
a row shows an address from it, and goes when a charging place names the charge instead: only the page's own CSS
says whether the credit shows. The charge's page shows it on its map. On a phone the page's line wraps, so the
station and its address are read whole; a station that could not be taken and an address that was not found say
why in the form, whose fields and buttons stay on the screen.
Skips where it cannot run (no playwright, no Chromium), like the other browser tests.
"""
import sqlite3

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api", reason="needs playwright + `playwright install chromium`")

import geohash
from web_in_a_browser import COUNT_CALENDAR_SWAPS, chromium, seed_database, served

WORK, SHOP, FAR, NOWHERE = (45.08, 7.69), (45.09, 7.70), (45.10, 7.71), (45.11, 7.72)
_CHARGE = ("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, energy_added_kwh,"
           " latitude, longitude, location_type, location_name) VALUES (?, 1, ?, ?, 40, 60, 9, ?, ?, 'AC', ?)")
_ADDRESS = ("INSERT OR REPLACE INTO addresses (geohash, latitude, longitude, provider, status, road, locality,"
            " looked_up_at) VALUES (?, ?, ?, 'nominatim', 'found', ?, ?, '')")
_OFFICE = ("INSERT INTO charging_places (id, vehicle_id, name, latitude, longitude, radius_m, rate, enabled)"
           " VALUES (1, 1, 'Office', 45.2, 7.8, 100, 0.2, 1)")
_LONG = ("Viale della Repubblica Partigiana e dei Martiri della Libertà", "San Giovanni in Persiceto")


def _address(point, road, town):
    return _ADDRESS, (geohash.encode(*point, 8), *point, road, town)


@pytest.fixture(scope="module")
def mate(tmp_path_factory):
    data = tmp_path_factory.mktemp("charge-credit")
    db = data / "leapmotor_mate.db"
    seed_database(db, "LVIN0000000000001", [
        ("INSERT INTO settings (key, value) VALUES ('timezone', 'UTC')", ()), (_OFFICE, ()),
        (_CHARGE, (1, "2026-07-04T08:00:00+00:00", "2026-07-04T09:00:00+00:00", *WORK, None)),
        (_CHARGE, (2, "2026-07-11T08:00:00+00:00", "2026-07-11T09:00:00+00:00", *SHOP, None)),
        _address(SHOP, "Via Po", "Torino"),
        (_CHARGE, (3, "2026-07-18T08:00:00+00:00", "2026-07-18T09:00:00+00:00", *FAR, "Ionity Area di Servizio")),
        _address(FAR, *_LONG),
        (_CHARGE, (4, "2026-07-25T08:00:00+00:00", "2026-07-25T09:00:00+00:00", *NOWHERE, "Ionity Area di Servizio"))])
    with served(data, db) as url:
        yield url, db


def _page(browser, width=1280):
    page = browser.new_page(viewport={"width": width, "height": 900})
    page.route("**://*.tile.openstreetmap.org/**", lambda r: r.abort())
    return page


def _open_day(page, url, cid):
    """The calendar opened on the charge's day, alone in it."""
    page.add_init_script(COUNT_CALENDAR_SWAPS + "; localStorage.setItem('lm_charges_view', 'calendar');")
    assert page.goto(f"{url}/charges?highlight={cid}").status == 200
    # The calendar block draws itself again on load: a row read before that swap is replaced.
    page.wait_for_function("window.settled >= 1")
    page.locator(f"#charges-day-drawer [data-charge-id='{cid}']").wait_for()
    return page.locator(f"#charges-day-drawer [data-charge-id='{cid}']").inner_text()


def _credit_shown(page):
    return page.locator("#charges-day-drawer [data-charges-list] [data-address-credit]").is_visible()


def _open_charge(page, url, cid, form=False):
    assert page.goto(f"{url}/charges/{cid}").status == 200
    if form:
        page.locator("[data-charge-edit]").first.click()
        page.locator("#charge-edit[open]").wait_for()


def _save(page):
    with page.expect_navigation():
        page.locator("#charge-edit [type=submit]").click()


def _where(page):
    return page.locator("[data-charge-where] p").first.inner_text()


def _credited_on_the_map(page):
    credit = page.locator("#charge-map .leaflet-control-attribution")
    return credit.is_visible() and "© OpenStreetMap" in credit.inner_text()


def _assign_office(page, url, cid):
    _open_charge(page, url, cid, form=True)
    page.locator("#ce-place").select_option("1")
    _save(page)
    assert _where(page).startswith("Office")


def test_the_credit_appears_when_a_charge_gets_an_address(mate):
    url, db = mate
    pw, browser = chromium(sync_api)
    try:
        page = _page(browser)
        _open_day(page, url, 1)
        assert not _credit_shown(page), "no row shows an address yet"
        with sqlite3.connect(db) as c:                       # the lookup answers
            c.execute(*_address(WORK, "Corso Francia", "Torino"))
        assert "Corso Francia, Torino" in _open_day(page, url, 1)
        assert _credit_shown(page)
        _open_charge(page, url, 1, form=True)
        page.locator("#ce-station").fill("Colonnina Lingotto")
        _save(page)
        assert _where(page) == "Colonnina Lingotto, Corso Francia, Torino"
        assert page.locator("[data-charge-where] [data-address-osm]").is_visible() and _credited_on_the_map(page)
        _assign_office(page, url, 1)
        assert "Corso Francia, Torino" in _where(page), "the charge keeps its address"
        assert _credited_on_the_map(page)
    finally:
        browser.close()
        pw.stop()


def test_the_credit_goes_when_the_only_address_gives_way_to_a_place(mate):
    url, _ = mate
    pw, browser = chromium(sync_api)
    try:
        page = _page(browser)
        assert "Via Po, Torino" in _open_day(page, url, 2) and _credit_shown(page)
        _assign_office(page, url, 2)
        row = _open_day(page, url, 2)
        assert "Office" in row and "Via Po" not in row
        assert not _credit_shown(page)
    finally:
        browser.close()
        pw.stop()


_LINE = """() => {
  const card = document.querySelector('[data-charge-where]').getBoundingClientRect(), p = document.querySelector('[data-charge-where] p');
  const inside = r => r.width > 0 && r.left >= card.left - 0.5 && r.right <= card.right + 0.5;
  const texts = [...p.querySelectorAll(':scope > span')];
  return {texts: texts.length, whole: p.scrollWidth <= p.clientWidth && texts.every(e => inside(e.getBoundingClientRect()))}; }"""

# What the form shows by a field, all of it within the form's own width.
_IN_THE_FORM = """selectors => {
  const form = document.querySelector('#charge-edit').getBoundingClientRect();
  return selectors.map(s => document.querySelector('#charge-edit ' + s).getBoundingClientRect())
    .map(r => r.width > 0 && r.left >= form.left - 0.5 && r.right <= form.right + 0.5 && form.right <= innerWidth); }"""


def test_on_a_phone_the_line_wraps_and_its_buttons_stay_on_the_screen(mate):
    url, _ = mate
    pw, browser = chromium(sync_api)
    try:
        page = _page(browser, width=390)
        _open_charge(page, url, 3, form=True)
        assert _where(page).replace("\n", " ") == "Ionity Area di Servizio, " + ", ".join(_LONG)
        assert page.evaluate(_LINE) == {"texts": 2, "whole": True}
        assert page.evaluate(_IN_THE_FORM, ["#ce-station", "[data-look-up=locate]"]) == [True, True]
    finally:
        browser.close()
        pw.stop()


def test_on_a_phone_a_warning_leaves_the_name_whole(mate):
    """An OCM id typed as the station without the OCM key answers with a warning, and nothing is written."""
    url, db = mate
    pw, browser = chromium(sync_api)
    try:
        page = _page(browser, width=390)
        _open_charge(page, url, 3, form=True)
        page.locator("#ce-station").fill("OCM-123456")
        page.locator("#charge-edit [type=submit]").click()
        page.locator("#charge-edit .sheet-error:not(:empty)").wait_for()
        assert page.locator("#charge-edit[open]").count() == 1
        assert page.evaluate(_IN_THE_FORM, [".sheet-error", "#ce-station", "[type=submit]"]) == [True, True, True]
        with sqlite3.connect(db) as c:
            assert c.execute("SELECT location_name FROM charges WHERE id = 3").fetchone() == ("Ionity Area di Servizio",)
        assert page.evaluate(_LINE) == {"texts": 2, "whole": True}
    finally:
        browser.close()
        pw.stop()


_BELOW = """() => {
  const button = document.querySelector('[data-look-up=address]'), said = button.nextElementSibling;
  return button.getBoundingClientRect().bottom <= said.getBoundingClientRect().top + 0.5; }"""


def test_on_a_phone_why_the_look_up_brought_no_address_has_a_row_of_its_own(mate):
    """The served web has no network, so the look-up fails and says how: under its button, not beside it."""
    url, _ = mate
    pw, browser = chromium(sync_api)
    try:
        page = _page(browser, width=390)
        _open_charge(page, url, 4, form=True)
        page.locator("[data-look-up=address]").click()
        page.locator("[data-look-up=address] + .sheet-found", has_text="Asking Nominatim failed: ").wait_for()
        assert page.evaluate(_IN_THE_FORM, ["[data-look-up=address]", "[data-look-up=address] + .sheet-found",
                                            "[data-look-up=locate]"]) == [True, True, True]
        assert page.evaluate(_BELOW)
    finally:
        browser.close()
        pw.stop()
