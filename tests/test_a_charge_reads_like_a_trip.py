"""A charge in the day drawer, and in the search results, is a row that leads to the charge's page, as a trip is
a row that leads to its own. The row says the times, the type, the duration, where it happened, the battery change,
the kWh, the cost and the note. The rest of the charge — the energy spelled out, the note in full, the chart, the
actions — is on its page, and what can be corrected is in the one form there, which opens on purpose.

3 July: a charge with a note, 40 → 60 %, 10 kWh, €5; one without a note. 5 July: one more charge.
"""
import re

import db as D
import db_reader
import pytest

pytest.importorskip("httpx", reason="Starlette's TestClient is built on httpx")
pytest.importorskip("fastapi", reason="web.main needs fastapi (absent in the minimal CI env)")

from test_a_days_heading_sums_up_its_trips import _client

_CHARGES = [(1, "03T08:00", "03T09:00", 10.0, 5.0, "Shaded spot, reliable"),
            (2, "03T17:00", "03T18:00", 7.0, 3.0, None),
            (3, "05T09:00", "05T11:00", 20.0, None, None)]


@pytest.fixture
def client(tmp_path, monkeypatch):
    path = str(tmp_path / "t.db")
    pdb = D.Database(path)
    c = pdb._conn
    c.execute("INSERT INTO vehicles (id, vin, car_type) VALUES (1,'LFZTEST0000000001','B10')")
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('timezone', 'UTC')")
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('setup_complete', '1')")
    for i, start, end, kwh, cost, note in _CHARGES:
        c.execute("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, energy_added_kwh,"
                  " cost, note, duration_min, max_power_kw, charge_type, location_type)"
                  " VALUES (?,1,?,?,40,60,?,?,?,60,7.2,'AC','HOME')",
                  (i, f"2026-07-{start}:00+00:00", f"2026-07-{end}:00+00:00", kwh, cost, note))
    c.execute("INSERT INTO charging_places (id, vehicle_id, name, latitude, longitude, radius_m, rate, enabled)"
              " VALUES (1, 1, 'Office', 45.2, 7.8, 100, 0.2, 1)")         # the form offers a place where there is one
    c.commit()
    c.close()
    monkeypatch.setattr(db_reader, "DB_PATH", path)
    monkeypatch.setattr(db_reader, "get_language", lambda: "en")
    return _client()


def _drawer(client, **params):
    return client.get("/api/charges/calendar/day", params={"year": 2026, "month": 7, **params}).text


def _row(html, cid):
    """The row of one charge, as markup."""
    m = re.search(rf'<a [^>]*data-charge-id="{cid}".*?</a>', html, re.DOTALL)
    assert m, f"no row for charge {cid}"
    return m.group(0)


def _page(client, cid):
    """The page of one charge, as markup: what it shows, and its form."""
    html = client.get(f"/charges/{cid}").text
    shown, form = html.split('<dialog class="sheet" id="charge-edit"', 1)
    return shown[shown.index('<div class="charge-page">'):], '<dialog class="sheet" id="charge-edit"' + form.split("</dialog>", 1)[0]


def _text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def test_the_row_says_what_a_trip_row_says(client):
    row = _row(_drawer(client, day=3), 1)
    assert 'href="charges/1"' in row
    text = _text(row)
    assert "08:00 – 09:00" in text and "Home" in text
    assert "1h 00m · 7.2 kW · AC" in text
    assert "40.0% → 60.0%" in text
    assert "+10.0 kWh" in text and "5.00 €" in text
    shown, form = _page(client, 1)
    text = _text(shown)
    assert "Peak power 7.2 kW" in text
    assert "40.0% → 60.0% (+20.0%)" in text                  # the battery change, as a trip row prints it
    assert "+10.0 kWh" in text and "5.00 €" in text and "/kWh" in text
    assert 'name="type"' in form and 'id="ce-cost"' in form and 'id="ce-station"' in form and 'id="ce-place"' in form, \
        "what the row's editors corrected is in the form"


def test_the_note_is_on_the_row_and_the_page_and_written_in_the_form(client):
    """A note reads on the row and on the charge's page, and the form there holds it to be edited; without one
    neither shows a line for it, and the form's field is empty."""
    html = _drawer(client, day=3)
    note = "Shaded spot, reliable"
    assert re.search(rf'<span class="charge-row-note">{note}</span>', _row(html, 1))
    shown, form = _page(client, 1)
    assert re.search(rf'<p [^>]*data-charge-note>{note}</p>', shown)
    assert re.search(rf'<textarea id="ce-note" name="note"[^>]*>{note}</textarea>', form)
    assert "charge-row-note" not in _row(html, 2)
    shown, form = _page(client, 2)
    assert "data-charge-note" not in shown
    assert re.search(r'<textarea id="ce-note" name="note"[^>]*></textarea>', form), "an empty field, to add one"


def test_the_rest_of_the_charge_is_on_its_page(client):
    row = _row(_drawer(client, day=3), 1)
    shown, form = _page(client, 1)
    for piece in ("In battery (DC)", 'id="pchart-1"', 'hx-delete="api/charges/1"'):
        assert piece in _text(shown) + shown and piece not in _text(row) + row, piece
    assert '<textarea id="ce-note" name="note"' in form and "<textarea" not in row + shown
    # The order: the energy, the note, the chart, then the actions; the form closed.
    assert (shown.index("(DC)") < shown.index("data-charge-note") < shown.index('id="pchart-1"')
            < shown.index('hx-delete="api/charges/1"'))
    assert not re.search(r"<dialog[^>]*\sopen\b", form), "the form opens on purpose"
    assert "data-charge-edit" in shown


def test_a_saved_note_answers_trimmed_and_escaped(client):
    """The save answers with the note as stored, in an attribute: trimmed, and
    escaped for the attribute it travels in."""
    said = client.post("/api/charges/2/note", data={"note": '  Bay "B" <near> the café  '}).text
    assert said.startswith('<span data-saved-note="Bay &quot;B&quot; &lt;near&gt; the café">✓ ')
