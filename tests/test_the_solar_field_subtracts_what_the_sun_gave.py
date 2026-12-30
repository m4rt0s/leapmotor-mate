"""#272 @kingean93 — the owner types the solar kWh of a charge, Mate bills only the rest.

He has solar, a mapped wallbox, and no Home Assistant helper: `custom_kwh` (beta #13) reads the
BOUGHT kWh off an HA entity, and he has no entity to read. So he types the number instead — and
types the one he can read straight off an inverter, which is what the sun gave, not what he bought.

The two directions matter, because they are the mistake this field is shaped around: a charge of
20.0 kWh with 8.0 from the roof costs 12.0 x the home price. Type 12.0 into a field labelled Solar
and the same charge costs 8.0 x the price — cheaper, plausible, and wrong in silence. Hence a
refusal above the measured energy, and a line on the charge that spells the whole subtraction out.

CI-safe: db_reader + template text, no fastapi.
"""
import sqlite3

import db as poller_db
import db_reader
import pytest

# D#505: the typed-kWh fields in the slot the type route answers with, and the two of the charge's edit form.
SLOT = __import__("pathlib").Path("web/templates/partials/charge_typed_kwh.html").read_text()
FORM = __import__("pathlib").Path("web/templates/partials/charge_edit.html").read_text()


@pytest.fixture()
def home_charge(tmp_path, monkeypatch):
    """A home charge the wallbox measured at 20.0 kWh, priced at 0.24 €/kWh."""
    path = str(tmp_path / "m.db")
    poller_db.Database(path)
    monkeypatch.setattr(db_reader, "DB_PATH", path)
    db_reader._get.cache_clear() if hasattr(db_reader._get, "cache_clear") else None
    con = sqlite3.connect(path)
    con.execute("INSERT INTO vehicles (id, vin) VALUES (1, 'V')")
    con.execute("INSERT INTO charges (id, vehicle_id, started_at, ended_at, start_soc, end_soc, "
                "energy_added_kwh, ac_energy_kwh, location_type) "
                "VALUES (1, 1, '2026-08-31T08:00:00+00:00', '2026-08-31T11:00:00+00:00', "
                "20.0, 60.0, 18.0, 20.0, 'HOME')")
    con.execute("INSERT INTO settings (key, value) VALUES ('price_home_kwh', '0.24')")
    con.execute("INSERT INTO settings (key, value) VALUES ('cost_modes', "
                "'{\"HOME\": \"solar_manual\"}')")
    con.commit()
    con.close()
    return path


def _charge(cid=1):
    con = sqlite3.connect(db_reader.DB_PATH)
    con.row_factory = sqlite3.Row
    row = con.execute("SELECT * FROM charges WHERE id=?", (cid,)).fetchone()
    con.close()
    return row


# ── the arithmetic ──────────────────────────────────────────────────────────────
def test_the_solar_share_is_subtracted_before_pricing(home_charge):
    """20.0 measured − 8.0 solar = 12.0 billed, at 0.24 → 2.88."""
    out = db_reader.set_charge_solar_kwh(1, 8.0)
    assert out["solar_kwh"] == 8.0
    assert out["cost"] == pytest.approx(2.88)


def test_no_figure_means_the_whole_charge_is_billed(home_charge):
    """The mode is on but nobody typed a number: a charge billed in full, never an uncosted one.

    Through `update_charge_type`, not `compute_cost` directly: the caller is what resolves the
    billed basis (the wallbox delta for a HOME charge that has one), and calling the coster on its
    own bills the battery figure instead — 4.32 rather than 4.80, which is the whole distinction
    this mode rests on."""
    out = db_reader.update_charge_type(1, "HOME")
    assert out["cost"] == pytest.approx(4.80)


def test_a_charge_entirely_off_the_roof_costs_nothing(home_charge):
    """Solar equal to the measured energy is a real case, not an error — and it is exactly 0,
    not None: None would read as "no price known" and drop the charge out of the average."""
    out = db_reader.set_charge_solar_kwh(1, 20.0)
    assert out["cost"] == 0.0


# ── the mistake it exists to catch ──────────────────────────────────────────────
def test_more_solar_than_the_wallbox_measured_is_refused(home_charge):
    """Typing what you BOUGHT where the solar goes. Refused, with the ceiling named — a silent
    clamp would price the mistake as a free charge and never say so."""
    out = db_reader.set_charge_solar_kwh(1, 25.0)
    assert out["error"] == "too_much"
    assert out["max"] == pytest.approx(20.0)
    assert _charge()["solar_kwh"] is None       # nothing was written
    assert _charge()["cost"] is None


def test_zero_takes_a_wrong_number_back(home_charge):
    """Every reader tests > 0, so a stored zero reads as never-typed and the cost returns to full."""
    db_reader.set_charge_solar_kwh(1, 8.0)
    out = db_reader.set_charge_solar_kwh(1, 0.0)
    assert out["cost"] == pytest.approx(4.80)


def test_an_empty_box_changes_nothing(home_charge):
    """The field opens empty every time: an accidental open followed by Enter must be a no-op."""
    db_reader.set_charge_solar_kwh(1, 8.0)
    before = _charge()["cost"]
    db_reader.set_charge_solar_kwh(1, None)
    assert _charge()["cost"] == before
    assert _charge()["solar_kwh"] == 8.0


# ── the mode is Casa-only, like both its relatives ──────────────────────────────
def test_the_mode_is_home_only():
    assert db_reader._mode_allowed("HOME", "solar_manual") is True
    for away in ("AC", "FAST", "HPC"):
        assert db_reader._mode_allowed(away, "solar_manual") is False


def _form(ac_energy_kwh=20.0, solar_mode=True):
    """The edit form of a home charge, as (its markup, {box: the types it is offered for})."""
    import re
    jinja2 = pytest.importorskip("jinja2", reason="needs jinja2 to render the form")
    env = jinja2.Environment(loader=jinja2.FileSystemLoader("web/templates"), autoescape=True)
    env.filters["dec"] = lambda v, n=1: f"{v:.{n}f}"
    env.filters["money"] = lambda v: f"€{v:.2f}"
    html = env.get_template("partials/charge_edit.html").render(
        c={"id": 1, "location_type": "HOME", "energy_added_kwh": 18.0, "ac_energy_kwh": ac_energy_kwh,
           "solar_kwh": None, "cost": 4.8},
        line=env.get_template("partials/_line_icons.html").module, t=lambda k: k, lang="en",
        charge_energy=db_reader.charge_energy_view, charge_types=db_reader.CHARGE_TYPES, currency={"symbol": "€"},
        gross_kwh_ok=lambda: True, solar_kwh_ok=lambda: True, solar_mode_on=lambda: solar_mode)
    return html, {box: set(types.split()) for types, box in
                  re.findall(r'<div class="sheet-field" data-for="([^"]*)"><label for="ce-(gross|solar)"', html)}


# ── and a charge never shows two boxes that both say "type the kWh" ─────────────
def test_the_two_fields_are_exclusive_on_a_charge():
    """A stored home-meter reading enables solar and excludes gross, independently of the headline.
    A form carrying
    both would ask for two different numbers in two identical-looking boxes."""
    assert "{% if e.has_home_meter %}" in SLOT
    assert "{% if not e.has_home_meter and" in SLOT
    assert "partials/charge_solar_kwh.html" in SLOT
    assert "not (solar_mode_on() and c.location_type == 'HOME')" in SLOT
    _, offered = _form()
    assert offered["solar"] == {"HOME"}
    assert offered["gross"] == {"AC", "FAST", "HPC", "FREE"}, "a type offers both boxes, or neither"


def test_a_charge_the_wallbox_missed_says_so_instead_of_hiding(home_charge):
    """Option 3, Silvio 31/08: the field is per-charge, so on a charge with no meter reading it
    would simply vanish and reappear on the next one. A line says why instead."""
    assert "solar_kwh_no_meter" in SLOT
    missed, offered = _form(ac_energy_kwh=None)
    assert 'data-for="HOME">solar_kwh_label: solar_kwh_no_meter</p>' in missed
    assert "solar" not in offered and "HOME" not in offered["gross"]
    assert "solar_kwh_no_meter" not in _form()[0], "said of a charge the wallbox did measure"


def test_the_flag_and_the_mode_are_template_globals():
    """Same lesson as #222 (@ghuaywen-ai): the fields are rendered by routes that build their own
    context, so a flag threaded through _ctx reaches the page and vanishes from what a route answers."""
    assert "solar_mode_on() and solar_kwh_ok()" in FORM
    main = __import__("pathlib").Path("web/main.py").read_text()
    assert "solar_kwh_ok=lambda" in main
    assert "solar_mode_on=db_reader.home_prices_by_solar" in main
    # ...and it reads the one setting it needs, not the whole pricing config: this is asked once
    # per charge drawn, and the full read measured 455 µs against 113 µs — 13.6 ms of a month's
    # page spent re-deriving one boolean thirty times.
    assert "def home_prices_by_solar" in __import__("pathlib").Path("web/db_reader.py").read_text()
