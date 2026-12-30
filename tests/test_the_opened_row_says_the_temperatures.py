"""A charge's page says, among the figures above its chart, what the chart's own readings
say: the battery's temperature at the first and the last reading, the outside temperature from its lowest
to its highest (each one figure when it did not change), and the average of the power readings while the
current flowed, so neither a pause nor a stretch without readings counts. No reading, no entry.

Charge 1: an hour at 7 kW, the battery from 23 to 38 °C, the outside air 22 °C throughout.
Charge 2: the same readings without temperatures. Charge 3: no readings at all.
Charges 4 and 5 (6 July), one plug-in as two pieces merged: an hour at 7 kW, then, twenty minutes later,
an hour at 14 kW. Charge 6 (7 July): a home charge from 18:00 to 04:00, at 5.7 kW until 22:00, no current
until 03:00, then an hour at 2.0 kW. Charges 7 and 8 (9 and 10 July): an hour at 7 kW whose readings survive only for its last
ten minutes, and only for its first and last ten.
"""
import re
from datetime import datetime, timedelta, timezone

import db as D
import db_reader
import pytest

pytest.importorskip("httpx", reason="Starlette's TestClient is built on httpx")
pytest.importorskip("fastapi", reason="web.main needs fastapi (absent in the minimal CI env)")

from test_a_days_heading_sums_up_its_trips import _client

_CHARGE = ("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, energy_added_kwh,"
           " duration_min, charge_type, location_type) VALUES (?,1,?,?,40,60,7.0,60,'AC','HOME')")
_SAMPLE = ("INSERT INTO positions (vehicle_id, recorded_at, charging, charge_voltage_v, charge_current_a, soc,"
           " battery_min_temp, outside_temp) VALUES (1,?,1,400,?,?,?,?)")   # current: -17.5 A is 7 kW


def _at(day, hour, minute=0):
    return datetime(2026, 7, day, hour, minute, tzinfo=timezone.utc)


@pytest.fixture
def client(tmp_path, monkeypatch):
    path = str(tmp_path / "t.db")
    pdb = D.Database(path)
    c = pdb._conn
    c.execute("INSERT INTO vehicles (id, vin, car_type) VALUES (1,'LFZTEST0000000001','B10')")
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('timezone', 'UTC')")
    c.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('setup_complete', '1')")   # or the page is the wizard
    for cid, day, temps in ((1, 3, True), (2, 4, False), (3, 5, None)):
        c.execute(_CHARGE, (cid, _at(day, 8).isoformat(), _at(day, 9).isoformat()))
        if temps is None:
            continue
        for k in range(13):
            c.execute(_SAMPLE, ((_at(day, 8) + timedelta(minutes=5 * k)).isoformat(), -17.5, 40 + 20 * k / 12,
                                23 + 15 * k / 12 if temps else None, 22 if temps else None))
    for cid, start, kwh, amps in ((4, _at(6, 8), 7.0, -17.5), (5, _at(6, 9, 20), 14.0, -35.0)):
        c.execute(_CHARGE.replace("7.0,60", "?,60"), (cid, start.isoformat(), (start + timedelta(hours=1)).isoformat(), kwh))
        for k in range(13):
            c.execute(_SAMPLE, ((start + timedelta(minutes=5 * k)).isoformat(), amps, 40 + k, 25, 20))
    c.execute("UPDATE charges SET merged_into_id = 4 WHERE id = 5")
    c.execute(_CHARGE.replace("7.0,60", "24.8,600"), (6, _at(7, 18).isoformat(), _at(8, 4).isoformat()))
    for start, hours, amps in ((_at(7, 18), 4, -14.25), (_at(8, 3), 1, -5.0)):
        for k in range(12 * hours + 1):
            c.execute(_SAMPLE, ((start + timedelta(minutes=5 * k)).isoformat(), amps, 40 + k / 4, 25, 20))
    for cid, day, kept in ((7, 9, lambda m: m >= 50), (8, 10, lambda m: m <= 10 or m >= 50)):
        c.execute(_CHARGE, (cid, _at(day, 8).isoformat(), _at(day, 9).isoformat()))
        for m in range(0, 61, 5):
            if kept(m):
                c.execute(_SAMPLE, ((_at(day, 8) + timedelta(minutes=m)).isoformat(), -17.5, 40 + m / 3, 25, 20))
    c.commit()
    c.close()
    monkeypatch.setattr(db_reader, "DB_PATH", path)
    monkeypatch.setattr(db_reader, "get_language", lambda: "en")
    return _client()


_BATTERY, _OUTSIDE = (rf"<dt>({name})</dt><dd>(.*?)</dd>" for name in ("Battery temp", "Outside"))
_AVERAGE = r'<dd class="charge-basis">([^<]* kW) (on average)</dd>'


def _facts(client, cid):
    """What the page says of the battery's temperature, the outside air and the average power, those it has."""
    html = client.get(f"/charges/{cid}").text
    assert 'class="charge-page"' in html
    return [" ".join(" ".join(m).split()) for fact in (_BATTERY, _OUTSIDE, _AVERAGE) for m in re.findall(fact, html, re.DOTALL)]


def test_the_line_says_the_batterys_temperature_the_air_and_the_average_power(client):
    assert _facts(client, 1) == ["Battery temp 23 → 38 °C", "Outside 22 °C", "7.0 kW on average"]


def test_without_temperatures_only_the_average_power(client):
    assert _facts(client, 2) == ["7.0 kW on average"]


def test_without_readings_none_of_them_is_there(client):
    assert _facts(client, 3) == [] and "No power data" in client.get("/charges/3").text


def test_they_come_above_the_chart(client):
    html = client.get("/charges/1").text
    assert all(re.search(fact, html, re.DOTALL).end() < html.index('id="pc-1"') for fact in (_BATTERY, _OUTSIDE, _AVERAGE))


def test_an_outside_air_that_changed_is_its_lowest_to_its_highest(client):
    """26 °C half-way, 22 °C again at the end: the range, not the first and the last reading."""
    import sqlite3
    with sqlite3.connect(db_reader.DB_PATH) as c:
        c.execute("UPDATE positions SET outside_temp = 26.4 WHERE recorded_at = ?", (_at(3, 8, 30).isoformat(),))
    assert _facts(client, 1)[1] == "Outside 22 – 26.4 °C"


def test_a_battery_that_kept_its_temperature_says_it_once(client):
    assert _facts(client, 5)[0] == "Battery temp 25 °C"


def test_the_readers_unit(client):
    db_reader.set_setting("unit_system", "imperial_us")
    assert _facts(client, 1)[:2] == ["Battery temp 73 → 100 °F", "Outside 71.6 °F"]


def test_the_average_power_leaves_out_the_pauses(client):
    """Four hours at 5.7 kW, five without current, an hour at 2.0 kW: 5.0 kW.
    A line drawn across the pause would make it 4.4."""
    assert _facts(client, 6)[-1] == "5.0 kW on average"


def test_readings_missing_from_part_of_a_charge_leave_its_average_alone(client):
    """The hour's 7 kWh is not divided by the minutes that kept their readings: the average is the readings' own."""
    assert _facts(client, 7)[-1] == "7.0 kW on average"
    assert _facts(client, 8)[-1] == "7.0 kW on average"


def test_a_merged_charges_average_is_over_the_whole_session(client):
    """An hour at 7 kW and an hour at 14 kW: 10.5 kW over the whole charge, as the row shows the merged charge,
    not the first piece's 7 kW, and the address of its second piece opens the whole charge; after a split each
    piece has its own again."""
    assert _facts(client, 4)[-1] == "10.5 kW on average"
    assert _facts(client, 5)[-1] == "10.5 kW on average"
    db_reader.unmerge_charges(4)
    assert _facts(client, 4)[-1] == "7.0 kW on average" and _facts(client, 5)[-1] == "14.0 kW on average"
