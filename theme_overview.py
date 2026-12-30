"""Theme: what fills the Overview's last-charge card: where that charge left the battery, the ones
before it and the month so far."""
import logging
from datetime import datetime

from markupsafe import Markup

import db_reader as db_r
import i18n


def _render_basic(env):
    """Under Mate's own card, when the new page could not go on."""
    lang = db_r.get_language()
    zone = db_r._local_tz()
    charges = db_r.get_charges(limit=200)
    if not charges:
        return ""
    now = datetime.now(zone)
    month = [c for c in charges if (at := db_r._local_dt(c["started_at"], zone)) and (at.year, at.month) == (now.year, now.month)]
    nice = env.filters["nice"]
    before = [{"id": c["id"], "when": i18n.fmt_day_month_year(lang, db_r._local_dt(c["started_at"], zone).date()),
               "kwh": nice(round(c.get("energy_added_kwh") or 0, 1)),
               "from": c.get("start_soc"), "to": c.get("end_soc")} for c in charges[1:4]]
    return env.get_template("partials/theme_overview_basic.html").render(
        es=lang == "es", last=charges[0], before=before, count=len(month),
        total=nice(round(sum(c.get("energy_added_kwh") or 0 for c in month), 1)))


def _render(env):
    lang = db_r.get_language()
    zone = db_r._local_tz()
    charges = db_r.get_charges(limit=200)
    if not charges:
        return env.get_template("partials/theme_overview.html").render(es=lang == "es", t=i18n.get_t(lang), last=None)
    now = datetime.now(zone)
    month = [c for c in charges if (at := db_r._local_dt(c["started_at"], zone)) and (at.year, at.month) == (now.year, now.month)]

    def told(c):
        """The energy its own page and Charges lead with: the wallbox or the charger's where there is one."""
        try:
            db_r.charge_places([c])                # the same name its page and the Charges rows give it
        except Exception:                          # no name, the charge still shows
            logging.getLogger("theme").exception("charge place unavailable")
        start, end = db_r._local_dt(c.get("started_at"), zone), db_r._local_dt(c.get("ended_at"), zone)
        return {"id": c["id"], "when": i18n.fmt_day_month_year(lang, start.date()) if start else "", "kwh": db_r.charge_energy_view(c)["headline_kwh"] or 0,
                "at": (f"{start:%H:%M}" + (f" → {end:%H:%M}" if end and end != start else "")) if start else "",
                "start": c.get("start_soc"), "end": c.get("end_soc"), "cost": c.get("cost"), "place": c.get("place") or c.get("location_name"), "free": c.get("is_free") or c.get("location_type") == "FREE",
                "took": f"{m // 60}h {m % 60:02d}m" if (m := round(c.get("duration_min") or 0)) >= 60 else f"{m} min"}   # as main._fmt_dur
    return env.get_template("partials/theme_overview.html").render(
        es=lang == "es", t=i18n.get_t(lang), last=told(charges[0]), before=[told(c) for c in charges[1:4]], count=len(month),
        total=sum(db_r.charge_energy_view(c)["headline_kwh"] or 0 for c in month))


def _tyres():
    """The four pressures from the last stored reading that has any, as Mate's one-word row reads them."""
    corners = db_r._TYRE_CORNERS
    cols = ", ".join(f"tire_{c}_bar, tire_{c}_alarm" for c in corners)
    row = db_r._get().execute(
        f"SELECT {cols} FROM (SELECT * FROM positions WHERE vehicle_id = COALESCE(?, vehicle_id) ORDER BY id DESC LIMIT 2000) WHERE "
        + " OR ".join(f"tire_{c}_bar IS NOT NULL" for c in corners) + " LIMIT 1", (db_r._current_vehicle_id(),)).fetchone()
    if not row:
        return None
    tone = {"too_low": "bad", "low": "warn", "normal": "ok", "high": "warn", "too_high": "bad"}
    out = {}
    for c in corners:
        status = db_r.tyre_status(row[f"tire_{c}_bar"], row[f"tire_{c}_alarm"])
        out[c] = {"bar": row[f"tire_{c}_bar"], "status": status, "tone": tone.get(status, "none")}
    return out


def _charge_now(status=None, session=None):
    """The charge in progress for Charges' "Now": what it has added, how long it has run, how old the last reading is
    (None while fresh), and the volts and amps."""
    status = status or db_r.get_latest_status() or {}
    session = session or {}
    soc, first, started = status.get("soc"), session.get("start_soc"), session.get("started_at")
    age = status.get("data_age_s") if status.get("data_age") else status.get("last_seen_s")
    since = db_r._utc(started) if started else None
    return {"kwh": max(db_r.soc_kwh(soc - first), 0) if soc is not None and first is not None else None,
            "minutes": max((datetime.now(since.tzinfo) - since).total_seconds() / 60, 0) if since else None,
            "stale_s": age if (age or 0) >= db_r.DATA_AGE_STALE_S else None,
            "volts": status.get("charge_voltage_v"), "amps": status.get("charge_current_a")}


def _stats_months():
    """Every month Mate holds, from the same sums as the monthly report it opens. The report may then swap its
    consumption and energy used for the cloud's, once that answers."""
    buckets, lang = db_r._collect_monthly_buckets(), db_r.get_language()
    months = [{"key": k, "label": i18n.fmt_month_year(lang, datetime.strptime(k, "%Y-%m")), "trips": b["trip_count"],
               "km": b["total_km"], "avg": b["avg_efficiency"], "kwh": b["charge_kwh"]}
              for k, b in sorted(buckets.items(), reverse=True) if b["trip_count"] or b["charge_count"]]
    years = []
    for m in months:
        if not years or years[-1]["year"] != m["key"][:4]:
            years.append({"year": m["key"][:4], "km": 0, "months": []})
        years[-1]["months"].append(m)
        years[-1]["km"] += m["km"]
    total = lambda k: sum(b[k] for b in buckets.values())
    places = [{"key": k, **{f: sum(b[k][f] for b in buckets.values()) for f in ("count", "kwh", "cost")}} for k in ("home", "public", "manual")]
    return {"months": months, "years": years, "places": [p for p in places if p["count"]], "count": total("charge_count"),
            "kwh": total("charge_kwh"), "priced": total("charge_count_priced"), "cost": round(total("charge_cost"), 2), "priced_kwh": total("charge_kwh_priced"),
            "unconfirmed": total("unconfirmed")}


def install(templates):
    def theme_stats_months():
        try:
            return _stats_months()
        except Exception:                     # the totals stand on their own
            logging.getLogger("theme").exception("months unavailable")
            return {}
    templates.env.globals["theme_stats_months"] = theme_stats_months

    def theme_last_charge():
        try:
            return Markup(_render_basic(templates.env))
        except Exception:                     # Mate's internals moved: the card stays as Mate draws it
            logging.getLogger("theme").exception("last charge extras unavailable")
            return Markup("")
    templates.env.globals["theme_last_charge"] = theme_last_charge

    def theme_charges_card():
        try:
            return Markup(_render(templates.env))
        except Exception:                     # the rest of the page stands
            logging.getLogger("theme").exception("last charge unavailable")
            return Markup("")
    templates.env.globals["theme_charges_card"] = theme_charges_card

    def theme_tyres():
        try:
            return _tyres()
        except Exception:                     # no drawing without pressures
            logging.getLogger("theme").exception("tyres unavailable")
            return None
    templates.env.globals["theme_tyres"] = theme_tyres

    def theme_charge_now(status=None, session=None):
        try:
            return _charge_now(status, session)
        except Exception:                     # the same: the words stay, the figures go
            logging.getLogger("theme").exception("charge figures unavailable")
            return {}
    templates.env.globals["theme_charge_now"] = theme_charge_now
