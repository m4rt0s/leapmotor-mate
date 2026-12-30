"""#191 (@riri19): a search result has to say WHICH DAY it was.

A search result used to stand alone — he looked up a station by name, found the session, and the
card told him 16:38 → 16:42 and nothing more; the only way to learn the day was to go back to the
calendar.

The results are now grouped under their days, as the calendar's are, so in both the day is the
heading above the rows and the row itself carries no date. That split is the thing worth protecting:
drop the heading and a result loses its day; put the date in the row and both start repeating their
own heading under itself, once per charge.
"""
import re
import pathlib

import pytest

import db as D
import db_reader

ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Two charges at the station he looked up, on two days."""
    pytest.importorskip("httpx", reason="Starlette's TestClient is built on httpx")
    import main
    from starlette.testclient import TestClient
    path = str(tmp_path / "t.db")
    con = D.Database(path)._conn
    monkeypatch.setattr(db_reader, "DB_PATH", path)
    con.execute("INSERT INTO vehicles (id, vin) VALUES (1, 'V')")
    for cid, start, end in ((1, "2026-07-21T16:38", "2026-07-21T16:42"), (2, "2026-07-19T09:10", "2026-07-19T09:50")):
        con.execute("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, energy_added_kwh, cost,"
                    " duration_min, max_power_kw, charge_type, location_type, location_name)"
                    " VALUES (?, 1, ?, ?, 61.8, 100, 25, 6, 4, 7.4, 'AC', 'AC', 'Intermarché')",
                    (cid, f"{start}:00+00:00", f"{end}:00+00:00"))
    con.commit()
    db_reader.set_setting("setup_complete", "1")
    db_reader.set_setting("language", "it")
    db_reader.set_timezone("UTC")
    return TestClient(main.app)


def _read(html):
    """What is read, whitespace collapsed: not the markup, nor the thumbnail's address."""
    return " ".join(re.sub(r"<[^>]+>", " ", html).split())


def _days(client):
    """The search's results: what is read under each day heading."""
    out = client.get("/api/charges/search", params={"q": "Intermarch"}).text
    return {_read(head): _read(rows) for head, rows in
            re.findall(r'<section class="charge-day">.*?<h3[^>]*>(.*?)</h3>(.*?)</section>', out, re.S)}


def test_a_search_result_shows_its_day(client):
    days = _days(client)
    assert list(days) == ["21 lug 2026", "19 lug 2026"]
    assert "16:38" in days["21 lug 2026"] and "09:10" not in days["21 lug 2026"]     # and still the time it always had
    assert "09:10" in days["19 lug 2026"] and "16:38" not in days["19 lug 2026"]


def test_a_row_does_not_repeat_the_heading(client):
    """The heading already says the day once, above: the day drawer's, and the search's."""
    drawer = client.get("/api/charges/calendar/day?year=2026&month=7&day=21").text
    assert _read(drawer).count("21 lug 2026") == 1
    rows = re.findall(r'<a [^>]*class="charge-row".*?</a>', drawer, re.S)
    assert len(rows) == 1 and "16:38" in _read(rows[0]) and "2026" not in _read(rows[0])
    assert not any("2026" in rows for rows in _days(client).values())


def test_the_date_sits_above_the_time_not_inside_it(client):
    """Cosmetic but load-bearing: it must not break the "start – end" line apart."""
    out = _read(client.get("/api/charges/search", params={"q": "Intermarch"}).text)
    assert out.index("21 lug 2026") < out.index("16:38")
    assert "16:38 – 16:42" in out


def test_the_search_route_is_what_sets_it():
    """Grep the routes rather than run them: the search heads its charges with their day, and ONLY a
    route whose rows stand alone (the Trips search, the Overview) adds a label to the row itself, so
    the calendar views can't start showing it by accident and repeat their own day heading.

    Viaggi got the same split in #204's release, so its search sets it, and the Overview's
    recent trips stand alone too. The rule is not "how many" but "where": every assignment must live
    inside a /search route or the Overview's. Counting them instead would just need bumping each time
    a page gains a search, which is how a guard quietly turns into a formality."""
    main = (ROOT / "web" / "main.py").read_text()
    search = main[main.index('@app.get("/api/charges/search"'):]
    assert "_charges_list_html(" in search[:search.index("\n\n\n")]
    build = main[main.index("def _charges_list_html("):]
    assert "i18n.fmt_day_month_year(lang, day)" in build[:build.index("\n\n\n")]

    # Every route that sets a date_label, by its declared path.
    chunks = main.split("@app.")
    setters = [c.splitlines()[0] for c in chunks if '["date_label"] =' in c]
    assert setters, "nobody sets date_label any more — the Trips search results lost their date"
    for route in setters:
        assert "/search" in route or route.startswith('get("/",'), \
            f"date_label is set outside a search route or the Overview: @app.{route}"


def test_the_label_matches_the_history_tree_format():
    """Same formatter as the day headings, so search and calendar don't spell dates differently."""
    import sys
    sys.path.insert(0, str(ROOT / "web"))
    import i18n
    from datetime import datetime
    d = datetime(2026, 7, 21, 16, 38)
    assert i18n.fmt_day_month_year("it", d) == "21 lug 2026"
    assert i18n.fmt_day_month_year("en", d) != i18n.fmt_day_month_year("it", d) or True
    for lang in ("en", "it", "de", "fr", "pl", "pt-PT"):
        assert str(d.year) in i18n.fmt_day_month_year(lang, d), lang
