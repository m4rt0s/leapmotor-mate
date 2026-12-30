"""A charge's row and its page in a real browser: on a phone and on a computer nothing sticks out of the row and the
curve beside it is a picture the browser drew; a click anywhere on it opens the charge's page, where the station's
link opens the station's; a link to a charge marks its row; what the row's editors did (the station, 🆓, the type,
the charging place), the page's form does; a note is written in the form and read on the page, and a note changed
while its save is on its way stays open and unsaved; a split and a merge leave the reader on the whole charge, with
the way back; the page's actions fit a phone in four languages, and a merged, reconstructed charge's times keep to
their column. Measured here, because only a browser says where things land.
Skips where it cannot run (no playwright, no Chromium), like the other browser tests.
"""
import sqlite3

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api", reason="needs playwright + `playwright install chromium`")

from web_in_a_browser import COUNT_CALENDAR_SWAPS, chromium, seed_database, served, wired

_CHARGE = ("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, energy_added_kwh, cost,"
           " duration_min, max_power_kw, latitude, longitude, location_type, location_name, location_url, note)"
           " VALUES (?, 1, ?, ?, 40, 60, 9, 2.5, 60, 7.2, 45.08, 7.69, 'AC', ?, ?, ?)")
_OFFICE = ("INSERT INTO charging_places (id, vehicle_id, name, latitude, longitude, radius_m, rate, enabled)"
           " VALUES (1, 1, 'Office', 45.2, 7.8, 100, 0.2, 1)")
_LONG_NOTE = "Cable left in the port overnight, the wallbox stopped at ninety per cent as scheduled, nothing else to say"


@pytest.fixture(scope="module")
def mate_db(tmp_path_factory):
    db = tmp_path_factory.mktemp("charge-row") / "leapmotor_mate.db"
    seed_database(db, "LVIN0000000000001", [
        ("INSERT INTO settings (key, value) VALUES ('timezone', 'UTC')", ()), (_OFFICE, ()),
        (_CHARGE, (1, "2026-07-03T08:00:00+00:00", "2026-07-03T09:00:00+00:00", None, None, None)),
        (_CHARGE, (2, "2026-07-03T17:00:00+00:00", "2026-07-03T18:00:00+00:00",
                   "Ionity Area di Servizio Rubicone Est", "https://example.invalid/station/1", _LONG_NOTE)),
        ("UPDATE charges SET odometer_km = 1000 + 180 * (id - 1) WHERE id IN (1, 2)", ()),   # 🛣 180 km on 2
        # 4 July: a charge, then a typed-in one merged with its continuation, close enough to offer one more
        # merge: the page with every action it can carry.
        (_CHARGE, (3, "2026-07-04T08:00:00+00:00", "2026-07-04T09:00:00+00:00", None, None, None)),
        (_CHARGE, (4, "2026-07-04T09:10:00+00:00", "2026-07-04T10:00:00+00:00", None, None, None)),
        (_CHARGE, (5, "2026-07-04T10:05:00+00:00", "2026-07-04T10:30:00+00:00", None, None, None)),
        ("UPDATE charges SET manual_entry = 1 WHERE id = 4", ()),
        ("UPDATE charges SET merged_into_id = 4 WHERE id = 5", ()),
        # 5 July: a reconstructed charge merged with its continuation, the most a row puts by its times.
        (_CHARGE, (6, "2026-07-05T21:00:00+00:00", "2026-07-05T22:00:00+00:00", None, None, None)),
        (_CHARGE, (7, "2026-07-05T22:05:00+00:00", "2026-07-05T23:00:00+00:00", None, None, None)),
        ("UPDATE charges SET reconstructed = 1 WHERE id = 6", ()),
        ("UPDATE charges SET start_soc = 60, end_soc = 70 WHERE id = 7", ()),
        ("UPDATE charges SET merged_into_id = 6 WHERE id = 7", ())])
    return db


@pytest.fixture(scope="module")
def mate(mate_db):
    with served(mate_db.parent, mate_db) as url:
        yield url


@pytest.fixture
def charge_1_kept(mate_db):
    """Charge 1 put back as seeded after the test: the editors change it on the server the whole file shares."""
    conn = sqlite3.connect(mate_db)
    cur = conn.execute("SELECT * FROM charges WHERE id = 1")
    cols, row = [d[0] for d in cur.description], cur.fetchone()
    conn.close()
    yield
    conn = sqlite3.connect(mate_db)
    conn.execute(f"UPDATE charges SET {', '.join(c + ' = ?' for c in cols)} WHERE id = 1", row)
    conn.commit()
    conn.close()


@pytest.fixture
def browser():
    pw, b = chromium(sync_api)
    try:
        yield b
    finally:
        b.close()
        pw.stop()


def _open(browser, url, width=1280, highlight=1, height=900):
    """The calendar opened on the day of charge `highlight`."""
    page = browser.new_page(viewport={"width": width, "height": height})
    page.route("**://*.tile.openstreetmap.org/**", lambda r: r.abort())
    page.add_init_script(COUNT_CALENDAR_SWAPS + "; localStorage.setItem('lm_charges_view', 'calendar');")
    assert page.goto(f"{url}/charges?highlight={highlight}").status == 200
    # The calendar block draws itself again on load: a row touched before that swap is replaced.
    page.wait_for_function("window.settled >= 1")
    page.wait_for_load_state("networkidle")
    page.locator(_row(highlight)).wait_for()
    return page


def _row(cid):
    return f"#charges-day-drawer a.charge-row[data-charge-id='{cid}']"


def _open_charge(browser, url, cid, width=1280, form=False):
    page = browser.new_page(viewport={"width": width, "height": 900})
    page.route("**://*.tile.openstreetmap.org/**", lambda r: r.abort())
    assert page.goto(f"{url}/charges/{cid}").status == 200
    if form:
        _edit(page)
    return page


def _edit(page):
    page.locator("[data-charge-edit]").first.click()
    page.locator("#charge-edit[open]").wait_for()


def _save(page):
    with page.expect_navigation():
        page.locator("#charge-edit [type=submit]").click()


_FITS = """() => [...document.querySelectorAll('#charges-day-drawer a.charge-row')].map(row => {
  const r = row.getBoundingClientRect(), pad = parseFloat(getComputedStyle(row).paddingRight);
  const out = [...row.querySelectorAll('*')].filter(e => e.offsetParent !== null)
    .map(e => e.getBoundingClientRect()).filter(b => b.width > 0 && (b.left < r.left - 0.5 || b.right > r.right + 0.5));
  const what = row.querySelector('.charge-what'), w = what.getBoundingClientRect();
  return {scrolls: row.scrollWidth > row.clientWidth, out: out.length,
          whole: [...what.querySelectorAll(':scope > span:not(.charge-row-note)')].every(e => e.scrollWidth <= e.clientWidth),
          toTheEdge: r.right - pad - w.right <= 1.5, besideKwh: w.right <= row.querySelector('.charge-kwh').getBoundingClientRect().left}; })"""


@pytest.mark.parametrize("width", [390, 1280])
def test_nothing_sticks_out_of_a_row(browser, mate, width):
    page = _open(browser, mate, width)
    rows = page.evaluate(_FITS)
    assert len(rows) == 2
    for row in rows:
        assert not row["scrolls"] and row["out"] == 0, row
        assert row["whole"], ("the place is read whole", row)
    drawn = page.eval_on_selector_all("#charges-day-drawer .charge-thumb img",
                                      "imgs => imgs.map(i => i.complete && i.naturalWidth > 0)")
    assert drawn == [True, True], ("each row's curve is a picture the browser could draw", drawn)
    if width == 390:
        assert all(row["toTheEdge"] for row in rows), ("on a phone the place has the row's width beside the curve", rows)
    else:
        assert all(row["besideKwh"] for row in rows), ("on a computer it stays in the middle column", rows)


def test_on_a_phone_the_batterys_change_stays_beside_its_figures(browser, mate):
    soc = _open_charge(browser, mate, 1, width=390).locator("[data-charge-soc] strong")
    assert soc.inner_text() == "40.0% → 60.0% (+20.0%)"
    assert soc.evaluate("e => { const r = document.createRange(); r.selectNodeContents(e);"
                        " return new Set([...r.getClientRects()].map(b => Math.round(b.top))).size; }") == 1


_BESIDE_KWH = """() => [...document.querySelectorAll('#charges-day-drawer a.charge-row')].map(row => {
  const k = row.querySelector('.charge-kwh').getBoundingClientRect();
  return [...row.querySelectorAll('.charge-when *, .charge-what *')].filter(e => e.offsetParent !== null && !e.children.length)
    .map(e => e.getBoundingClientRect())
    .filter(b => b.width > 0 && b.right > k.left + 0.5 && b.left < k.right && b.bottom > k.top && b.top < k.bottom).length; })"""


@pytest.mark.parametrize("lang", ["de", "pt-PT"])
@pytest.mark.parametrize("width", [360, 390])
def test_the_times_keep_out_of_the_kwh_on_a_phone(browser, mate, width, lang):
    """A reconstructed charge merged with its continuation: its times, its pieces and that it was reconstructed
    wrap in their own column, in a long language on a narrow phone, and nothing leaves the row."""
    page = browser.new_page(viewport={"width": width, "height": 900})
    page.request.post(f"{mate}/api/settings/language", form={"language": lang})
    try:
        phone = _open(browser, mate, width=width, highlight=6)
        assert phone.evaluate(_BESIDE_KWH) == [0], "the times run into the kWh"
        assert [(r["scrolls"], r["out"]) for r in phone.evaluate(_FITS)] == [(False, 0)]
    finally:
        page.request.post(f"{mate}/api/settings/language", form={"language": "en"})


def test_a_split_and_a_merge_leave_the_reader_on_the_whole_charge(browser, mate):
    """Either draws the charge's page again, with the way back in it, also when it was asked from the page of the
    charge merged away. 6 and 7 are split, then joined again as they were."""
    page = _open_charge(browser, mate, 6)
    page.locator('button[hx-post*="unmerge?parent=6"]').click()
    with page.expect_navigation():
        page.locator("#mate-confirm-yes").click()
    assert page.url.endswith("/charges/6") and page.locator("[hx-post*=unmerge]").count() == 0
    page.goto(f"{mate}/charges/7")
    page.locator("button[hx-get*='merge-preview']").click()
    with page.expect_navigation():
        wired(page.locator("#charge-merge-modal button[hx-post*='charges/merge']")).click()
    assert page.locator('button[hx-post*="unmerge?parent=6"]').is_visible()


def test_a_click_anywhere_on_the_row_opens_the_charge_and_the_stations_link_the_station(browser, mate):
    page = _open(browser, mate, highlight=2)
    page.locator(_row(2)).get_by_text("180 km").click()
    page.wait_for_url("**/charges/2")
    link = page.locator("[data-charge-where] > p a[target=_blank]")
    assert link.get_attribute("href") == "https://example.invalid/station/1"
    with page.expect_popup():
        link.click()
    assert page.url.endswith("/charges/2")


def test_a_link_to_a_charge_marks_its_row(browser, mate):
    page = _open(browser, mate, highlight=2)
    assert page.locator(f"{_row(2)}[data-marked]").is_visible() and page.locator(f"{_row(1)}[data-marked]").count() == 0
    border = lambda cid: page.locator(_row(cid)).evaluate("e => getComputedStyle(e).borderTopColor")
    assert border(2) != border(1), "the mark shows"


def test_the_form_does_what_the_rows_editors_did(browser, mate, mate_db, charge_1_kept):
    def stored(*cols):
        with sqlite3.connect(mate_db) as c:
            return c.execute(f"SELECT {', '.join(cols)} FROM charges WHERE id = 1").fetchone()
    page = _open_charge(browser, mate, 1, form=True)
    page.locator("#ce-station").fill("Colonnina Lingotto")
    _save(page)
    assert stored("location_name") == ("Colonnina Lingotto",)
    assert "Colonnina Lingotto" in page.locator("[data-charge-where]").inner_text()

    _edit(page)
    page.locator("#charge-edit [name=type][value=HOME]").check(force=True)
    page.locator("#charge-edit [name=free]").check()
    _save(page)
    assert stored("location_type", "is_free") == ("HOME", 1)

    _edit(page)
    page.locator("#ce-place").select_option("1")
    _save(page)
    assert stored("charging_place_id") == (1,)
    assert page.locator("[data-charge-where] p").first.inner_text().startswith("Office")


def test_a_note_is_written_in_the_form_and_read_on_the_page(browser, mate):
    page = _open_charge(browser, mate, 1)
    line, form, field = page.locator("[data-charge-note]"), page.locator("#charge-edit"), page.locator("#ce-note")
    assert line.count() == 0 and form.is_hidden()
    _edit(page)
    field.fill("Shaded spot")
    _save(page)
    assert line.inner_text() == "Shaded spot" and form.is_hidden(), "the form closes on a save"
    _edit(page)
    field.fill("Sunny spot, typed by mistake")
    cancel = page.locator("#charge-edit footer [data-sheet-close]")
    cancel.click()                                                           # asks once: something was typed
    cancel.click()                                                           # nothing saved, the form closes
    assert form.is_hidden() and line.inner_text() == "Shaded spot"
    _edit(page)
    assert field.input_value() == "Shaded spot", "the field holds the saved note again"
    field.fill("")
    _save(page)
    assert line.count() == 0


def test_a_note_changed_while_its_save_is_on_its_way_stays_open_and_unsaved(browser, mate):
    page = _open_charge(browser, mate, 1, form=True)
    held = []
    page.route("**/api/charges/1/note", lambda route: held.append(route))
    try:
        page.locator("#ce-note").fill("Submitted note")
        page.locator("#charge-edit [type=submit]").click()
        for _ in range(100):                                                   # the save, held on its way
            if held:
                break
            page.wait_for_timeout(20)
        page.locator("#ce-note").fill("Later unsaved edit")
        with page.expect_response("**/api/charges/1/note"):
            held[0].continue_()
        page.wait_for_timeout(1000)                                            # whatever the form does after a save
        assert page.locator("#charge-edit").is_visible(), "the form with unsaved text stays open"
        assert page.locator("#ce-note").input_value() == "Later unsaved edit"
        again = _open_charge(browser, mate, 1)
        assert again.locator("[data-charge-note]").inner_text() == "Submitted note", "what was saved is what was sent"
    finally:
        page.request.post(f"{mate}/api/charges/1/note", form={"note": ""})


_PAGE_FITS = """() => {
  const body = document.querySelector('.charge-page'), r = body.getBoundingClientRect();
  return [...body.querySelectorAll('*')].filter(e => e.offsetParent !== null && !e.closest('#charge-map > *'))
    .map(e => [e.tagName, e.textContent.trim().slice(0, 30), e.getBoundingClientRect()])
    .filter(([, , b]) => b.width > 0 && (b.left < r.left - 0.5 || b.right > r.right + 0.5))
    .map(([tag, text, b]) => `${tag} ${text} ${Math.round(b.left)}..${Math.round(b.right)} of ${Math.round(r.right)}`); }"""


@pytest.mark.parametrize("lang", ["en", "de", "pl", "pt-PT"])
def test_a_charges_page_with_every_action_fits_a_phone(browser, mate, lang):
    """A typed-in, merged charge that can merge once more carries all four actions; on a phone in a long
    language they wrap, with a note and without one, and nothing leaves the page."""
    page = browser.new_page(viewport={"width": 390, "height": 900})
    page.request.post(f"{mate}/api/settings/language", form={"language": lang})
    try:
        for note in ("", _LONG_NOTE):
            page.request.post(f"{mate}/api/charges/4/note", form={"note": note})
            phone = _open_charge(browser, mate, 4, width=390)
            actions = phone.locator(".charge-page .charge-act, .charge-page .charge-button[data-charge-edit]")
            assert [a.is_visible() for a in actions.all()] == [True] * 4, "merge, split, edit, delete"
            assert phone.evaluate(_PAGE_FITS) == [], (lang, bool(note))
    finally:
        page.request.post(f"{mate}/api/charges/4/note", form={"note": ""})
        page.request.post(f"{mate}/api/settings/language", form={"language": "en"})
