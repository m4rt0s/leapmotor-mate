"""Theme: one day of the car, the way a calendar shows it. Figures, a 24 h bar and a timeline of
trips, charges and the stops between them, each holding the small events that happened in it.
Built from the same moments Mate's Events log is made of; that log stays one tab away."""
import logging
from datetime import date, datetime, timedelta, timezone

from markupsafe import Markup

import db_reader as db_r
import i18n


def _moments(first, last, t, lang):
    """Every moment from `first` to `last` (local days), composed as get_events_grouped does."""
    db, vehicle, zone = db_r._get(), db_r._current_vehicle_id(), db_r._local_tz()
    start = datetime(first.year, first.month, first.day, tzinfo=zone).astimezone(timezone.utc)
    end = (datetime(last.year, last.month, last.day, tzinfo=zone) + timedelta(days=1)).astimezone(timezone.utc)
    items = (db_r._signal_moments(db, vehicle, set(db_r.EVENT_SIGNAL_KINDS), start, end)
             + db_r._trip_moments(db, vehicle, start, end)
             + db_r._charge_moments(db, vehicle, start, end)
             + db_r._command_moments(db, start, end))
    items = [m for m in items if start <= m["t"] < end]
    db_r._add_context(items, db, vehicle)
    live = db_r.events_live(db, vehicle)
    places = [dict(p) for p in db.execute(
        "SELECT id, name, latitude, longitude, radius_m FROM charging_places"
        " WHERE vehicle_id = COALESCE(?, vehicle_id) AND enabled = 1", (vehicle,))]
    for m in items:
        db_r._present_event(m, zone, live, t, places, lang)
    first_seen = db.execute("SELECT MIN(recorded_at) FROM positions WHERE vehicle_id = COALESCE(?, vehicle_id)",
                            (vehicle,)).fetchone()[0]
    return sorted(items, key=lambda m: m["t"]), zone, first_seen


def _span(minutes):
    minutes = int(round(minutes))
    return f"{minutes // 60} h {minutes % 60:02d} min" if minutes >= 60 else f"{minutes} min"


def _day(day, lang, env):
    es = lang == "es"
    say = (lambda a, b: a if es else b)
    t = i18n.get_t(lang)
    f = env.filters
    items, zone, first_seen = _moments(day - timedelta(days=14), day, t, lang)
    now = datetime.now(zone)
    begin = datetime(day.year, day.month, day.day, tzinfo=zone)
    finish = begin + timedelta(days=1)
    seen = db_r._local_dt(first_seen, zone) if first_seen else None

    sessions = {}
    for m in items:
        if m["source"] in ("trip", "charge"):
            s = m.get("session") or {}
            one = sessions.setdefault((m["source"], s.get("id")), {"kind": m["source"], "s": s, "from": None, "to": None,
                                                                    "place": {}})
            one["from" if m["on"] else "to"] = m["t"].astimezone(zone)
            one["place"]["start" if m["on"] else "end"] = m.get("place")
    for one in sessions.values():
        s = one["s"]
        one["from"] = one["from"] or (db_r._local_dt(s.get("started_at"), zone) if s.get("started_at") else begin)
        one["open"] = one["to"] is None and not s.get("ended_at")
        one["to"] = one["to"] or (db_r._local_dt(s["ended_at"], zone) if s.get("ended_at") else now)
    ordered = sorted(sessions.values(), key=lambda o: o["from"])

    # Where the car was left: the last place a session ended at, before the moment asked about.
    def left_at(moment):
        where = None
        for o in ordered:
            if o["to"] <= moment:
                where = o["place"].get("end") if o["kind"] == "trip" else o["place"].get("start") or o["place"].get("end")
        return where

    db, vehicle = db_r._get(), db_r._current_vehicle_id()

    def soc_at(moment):
        row = db.execute("SELECT soc, recorded_at FROM positions WHERE vehicle_id = COALESCE(?, vehicle_id)"
                         " AND soc IS NOT NULL AND recorded_at <= ? ORDER BY recorded_at DESC LIMIT 1",
                         (vehicle, moment.astimezone(timezone.utc).isoformat())).fetchone()
        at = db_r._local_dt(row[1], zone) if row else None
        return row[0] if at and moment - at < timedelta(hours=1) else None

    until = min(finish, now)
    known_from = max(begin, seen) if seen else until
    blocks, cursor = [], known_from
    totals = {"km": 0.0, "trips": 0, "drive": 0.0, "kwh": 0.0, "charges": 0}

    # Stretches the cloud was silent and the car moved: no trip was recorded, but it was not parked either.
    try:
        silent = [(db_r._local_dt(r[0], zone), db_r._local_dt(r[1], zone), r[2]) for r in db.execute(
            "SELECT started_at, ended_at, distance_km FROM offline_gaps WHERE vehicle_id = COALESCE(?, vehicle_id)", (vehicle,))]
    except Exception:
        silent = []
    said = {"where": None}                       # the last place written, so it is not written again

    def parked(a, b):
        if (b - a).total_seconds() < 60:
            return
        lost = [km for x, y, km in silent if x and y and x < b and y > a and km]
        if lost:
            km = str(f["dist"](sum(lost)))
            blocks.append({"kind": "unknown", "from": a, "to": b, "href": None, "title": say("Sin conexión con el coche", "No connection to the car"),
                           "sub": say(f"recorrió {km} sin registrar", f"{km} driven, not recorded")})
            said["where"] = None
            return
        where = left_at(a)
        sub = ""
        # What the battery lost (or gained) standing there, from the car's own readings at both ends.
        before, after = soc_at(a), soc_at(b)
        if before is not None and after is not None and abs(after - before) >= 0.5:
            sub = f"{say('batería', 'battery')} {after - before:+.1f}\u00a0%".replace("-", "−").replace(".", "," if es else ".")
        blocks.append({"kind": "parked", "from": a, "to": b, "sub": sub,
                       "title": say("Aparcado ", "Parked ") + _span((b - a).total_seconds() / 60)
                       + (f" {say('en', 'at')} {where}" if where and where != said["where"] else ""), "href": None})
        said["where"] = where

    for o in ordered:
        a, b = max(o["from"], begin), min(o["to"], until)
        if b <= begin or a >= until or b < a:
            continue
        s, parts = o["s"], []
        parked(cursor, a)
        # One that crosses midnight counts whole on the day it began, as on its own page; the other day only shows its stretch.
        begins = o["from"] >= begin
        minutes = (o["to"] - o["from"]).total_seconds() / 60
        if o["kind"] == "trip":
            km = s.get("distance_km")
            if begins:
                totals["trips"] += 1
                totals["drive"] += minutes
                totals["km"] += km or 0
            where = o["place"].get("end")
            title = (say("Viaje a ", "Trip to ") + where) if where else say("Viaje", "Trip")
            if o["open"]:
                title = say("En marcha", "Driving now")
            if km is not None:
                parts.append(f["dist"](km))
            parts.append(_span(minutes))
            if s.get("start_soc") is not None and s.get("end_soc") is not None:
                parts.append(f"{s['start_soc']:.0f}\u00a0% → {s['end_soc']:.0f}\u00a0%")
            if o["place"].get("start") and o["place"]["start"] != said["where"]:
                parts.append(say("desde ", "from ") + o["place"]["start"])
            href = None if o["open"] else f"trips/{s.get('id')}"
        else:
            kwh = s.get("energy_added_kwh", s.get("kwh"))
            if begins:
                totals["charges"] += 1
                totals["kwh"] += kwh or 0
                totals["unknown"] = totals.get("unknown", False) or kwh is None or (o["open"] and not kwh)
            where = o["place"].get("start") or o["place"].get("end")
            title = say("Cargando", "Charging") if o["open"] else say("Carga", "Charge")
            title += f" {say('en', 'at')} {where}" if where else ""
            if kwh is not None and (kwh or not o["open"]):
                parts.append(f"+{f['dec'](kwh, 1)} kWh")
            parts.append(_span(minutes))
            if s.get("start_soc") is not None and s.get("end_soc") is not None:
                parts.append(f"{s['start_soc']:.0f}\u00a0% → {s['end_soc']:.0f}\u00a0%")
            if str(s.get("charge_type") or "").upper() in ("AC", "DC"):
                parts.append(s["charge_type"].upper())
            if s.get("cost") is not None:
                parts.append(str(f["money"](s["cost"])))
            href = f"charges?highlight={s.get('id')}"
        if not begins:
            parts = [say("empezó el ", "started ") + f"{i18n.fmt_day_month_year(lang, o['from'].date())}, {o['from']:%H:%M}"]
        elif o["to"] > finish:
            parts.append(say("terminó el ", "ended ") + f"{i18n.fmt_day_month_year(lang, o['to'].date())}, {o['to']:%H:%M}")
        said["where"] = where or said["where"]
        blocks.append({"kind": o["kind"], "from": a, "to": b, "open": o["open"], "title": title,
                       "sub": " · ".join(str(p) for p in parts), "href": href})
        cursor = max(cursor, b)
    parked(cursor, until)
    blocks.sort(key=lambda x: (x["from"], x["to"]))

    # The small events: each under the block it happened in (a trip or a charge before the stop around it).
    for x in blocks:
        x["events"] = []
    for m in items:
        at = m["t"].astimezone(zone)
        if m["source"] in ("trip", "charge") or not begin <= at < finish:
            continue
        inside = [x for x in blocks if x["from"] <= at <= x["to"]]
        inside.sort(key=lambda x: x["kind"] == "parked")
        home = inside[0] if inside else (min(blocks, key=lambda x: abs((x["from"] - at).total_seconds())) if blocks else None)
        label = m["label"] + (f" · {m['extra']}" if m.get("extra") else "")
        if home is None:
            blocks.append(home := {"kind": "parked", "from": at, "to": at, "title": say("Sin viajes ni cargas", "No trips or charges"),
                                   "sub": "", "href": None, "events": []})
        home["events"].append({"time": at.strftime("%H:%M"), "label": label})

    def left(moment):
        return round(max(0.0, min(1.0, (moment - begin) / (finish - begin))) * 100, 3)

    for x in blocks:
        x["left"], x["width"] = left(x["from"]), round(left(x["to"]) - left(x["from"]), 3)
        x["time"] = f"{x['from']:%H:%M} – " + (say("ahora", "now") if x.get("open") or (x["to"] == until == now) else
                                              ("24:00" if x["to"] == finish else f"{x['to']:%H:%M}"))

    since, until_utc = db_r._bounds(begin.astimezone(timezone.utc), finish.astimezone(timezone.utc))
    # What the day's finished trips took from the battery, added and averaged by Mate's own rule.
    used = db_r.trips_totals(db_r.get_trips(limit=1_000_000, since=since, until=until_utc))
    kwh, eff = used.get("kwh_used"), used.get("avg_eff")
    today = now.date()
    heading = say("Hoy", "Today") if day == today else say("Ayer", "Yesterday") if day == today - timedelta(days=1) else None
    full = i18n.fmt_day_month_year(lang, day)
    one, many = (say("viaje", "trip"), say("viajes", "trips")), (say("carga", "charge"), say("cargas", "charges"))
    figures = []                                 # only what there was: a day at home has no row of zeros
    if totals["trips"]:
        figures = [
            (say("Recorrido", "Distance"), str(f["dist"](totals["km"])), f"{totals['trips']} {one[totals['trips'] != 1]}, {_span(totals['drive'])}"),
            (say("Consumido", "Used"), "—" if kwh is None else f"{f['dec'](kwh, 1)} kWh", say("en los viajes", "on trips")),
            (say("Consumo medio", "Average use"), "—" if eff is None else f"{f['dec'](eff, 1)} kWh", say("cada 100 km", "per 100 km"))]
    if totals["charges"]:
        figures.append((say("Cargado", "Charged"), "—" if totals.get("unknown") and not totals["kwh"] else f"{f['dec'](totals['kwh'], 1)} kWh",
                        f"{totals['charges']} {many[totals['charges'] != 1]}"))
    return env.get_template("partials/theme_day.html").render(
        heading=heading or full, full=full if heading else "", day=day.isoformat(),
        today=today.isoformat(), prev=(day - timedelta(days=1)).isoformat(), next=(day + timedelta(days=1)).isoformat() if day < today else None,
        figures=figures, blocks=blocks, now=left(now) if day == today else None, es=es)


def install(templates):
    def theme_day(request):
        try:
            try:
                day = date.fromisoformat(request.query_params.get("day", ""))
            except ValueError:
                day = datetime.now(db_r._local_tz()).date()
            day = min(day, datetime.now(db_r._local_tz()).date())
            return Markup(_day(day, db_r.get_language(), templates.env))
        except Exception:                     # Mate's internals moved: its own log still works
            logging.getLogger("theme").exception("day view unavailable")
            return Markup("")
    templates.env.globals["theme_day"] = theme_day
