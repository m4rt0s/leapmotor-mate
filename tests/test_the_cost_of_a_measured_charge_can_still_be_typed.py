"""The real total paid can be typed on ANY charge, not only on one entered by hand (#308).

@adoewa's tariff is 0.3024 €/kWh; his last charge cost 18.10 and Mate printed 17.95. He asked
whether a charge recorded by Mate can be corrected afterwards, and was told that editing the cost
"only applies to charges entered by hand" — the ✏️ panel, which is indeed gated on `manual_entry`.

That answer left out the box for the price paid, which is a different control: since v3.16.0
(`fix: separate manual cost from charge type`) every charge carries one for the total its owner
actually paid, with the current figure shown and a way back to the computed price. It is in the edit
form of the charge's page (`charge_edit.html`).

This test reads the rendered page, not the template: the claim being pinned is what the owner of a
MEASURED charge can see and press. It gets there the way they do: the day of the calendar, the
charge's row, the page the row leads to.
"""
import re
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import db as poller_db
import db_reader
import pytest


def _charge_page(cli) -> str:
    """The charge's page, by the link on its row in the day drawer of the Charges calendar."""
    # The calendar uses the configured local date, not the stored UTC date.
    stamp = db_reader.get_charge(1)["started_at"]
    d = datetime.fromisoformat(stamp).astimezone(ZoneInfo("Europe/Rome"))
    day = cli.get("/api/charges/calendar/day",
                  params={"year": d.year, "month": d.month, "day": d.day}).text
    row = re.search(r'<a href="(charges/1)" class="charge-row"', day)
    assert row, "the day does not lead to its charge"
    return cli.get("/" + row.group(1)).text


def _cost_field(html) -> str:
    """The price box of the edit form with the hint under it."""
    return re.search(r'<div class="sheet-field" data-cost>.*?</small></div>', html, re.S).group(0)


@pytest.fixture(params=["2026-09-24T12:00:00+00:00", "2026-09-24T22:30:00+00:00"])
def measured(tmp_path, monkeypatch, request):
    """One charge Mate recorded itself — manual_entry unset, cost computed from the tariff."""
    path = str(tmp_path / "i308.db")
    poller_db.Database(path)
    monkeypatch.setattr(db_reader, "DB_PATH", path)
    con = sqlite3.connect(path)
    con.execute("INSERT INTO vehicles (id, vin) VALUES (1, 'C10')")
    con.execute(
        "INSERT INTO charges (id, vehicle_id, started_at, ended_at, energy_added_kwh, "
        "charge_type, location_type, cost) VALUES (1, 1, ?, ?, 59.83, 'AC', 'HOME', 17.95)",
        (request.param, request.param))
    con.commit()
    con.close()
    db_reader.set_setting("timezone", "Europe/Rome")
    return path


def test_a_measured_charge_offers_the_box_for_the_total_actually_paid(measured):
    pytest.importorskip("httpx", reason="Starlette's TestClient is built on httpx")
    pytest.importorskip("fastapi")
    import main
    from starlette.testclient import TestClient

    db_reader.set_setting("setup_complete", "1")
    html = _charge_page(TestClient(main.app))

    assert re.search(r"<button[^>]* data-charge-edit>", html) and 'id="ce-cost"' in _cost_field(html), \
        "a charge Mate recorded itself shows no way to type the total that was really paid"
    assert "api = 'api/charges/1/'" in html and "jobs.push(['cost', { cost: num('cost') }])" in html, \
        "the box is drawn but posts nowhere"


def test_the_box_shows_the_figure_it_would_replace(measured):
    """The computed price stands under an EMPTY box, so that an estimate is never saved as if it had
    been paid. A typed total is in the box: emptying it goes back to the computed one, so the box has
    to show what would be lost."""
    pytest.importorskip("httpx", reason="Starlette's TestClient is built on httpx")
    pytest.importorskip("fastapi")
    import main
    from starlette.testclient import TestClient

    db_reader.set_setting("setup_complete", "1")
    html = _charge_page(TestClient(main.app))

    field = _cost_field(html)
    assert re.search(r'id="ce-cost"[^>]*value=""', field), "the estimate is in the box as if it had been paid"
    assert re.search(r"<small>17\.95\s€", field), "the box does not show the charge's current figure"

    db_reader.set_charge_cost(1, 18.10)
    assert re.search(r'id="ce-cost"[^>]*value="18\.10"', _cost_field(_charge_page(TestClient(main.app)))), \
        "the cost box does not open on the total that was typed"
