"""Theme: the service plan by visit instead of twenty loose cards. What falls due together is done
together, so items are grouped by their interval and split into what gets replaced and what gets checked."""


MONTHS = "ene feb mar abr may jun jul ago sep oct nov dic".split()


def due(rows, plan, logs, bdate, bkm):
    """Both limits of a visit, whichever comes first: the earliest day and the lowest odometer among its jobs."""
    from datetime import date
    from maintenance import _add_months, _dist
    import units
    kms, days = [], []
    for r in rows:
        i, log = plan.get(r["service_type"], {}), logs.get(r["service_type"])
        km = log["done_odometer_km"] if log and log["done_odometer_km"] is not None else bkm
        day = date.fromisoformat(log["done_date"][:10]) if log else bdate
        if i.get("interval_km") and km is not None:
            kms.append(km + i["interval_km"])
        if i.get("interval_months") and day:
            days.append(_add_months(day, i["interval_months"]))
    km = _dist(min(kms), "es", units.get_unit_system()) if kms else ""
    day = f"{min(days).day} {MONTHS[min(days).month - 1]} {min(days).year}" if days else ""
    if day:
        return f"Antes del {day}" + (f" o a los {km}" if km else "")
    return f"A los {km}" if km else ""


def groups(rows, pack_items, logs=None, bdate=None, bkm=None):
    plan = {i["service_type"]: i for i in pack_items}
    km_of_months = {}
    for i in pack_items:
        if i.get("interval_km") and i.get("interval_months"):
            km_of_months.setdefault(i["interval_months"], i["interval_km"])
    out = {}
    for n, row in enumerate(rows, 1):
        i = plan.get(row["service_type"], {})
        km, months = i.get("interval_km"), i.get("interval_months")
        km = km or km_of_months.get(months)          # wipers go by time alone: they join the yearly visit
        key = (km or 10 ** 9, 0 if km else months or 0)
        g = out.setdefault(key, {"km": km, "rows": []})
        row["n"] = n
        row["name"], _, _ = row["label"].partition(" — ")
        row["kind"] = "replace" if row["service_type"].endswith("_replace") else "check"
        g["rows"].append(row)

    rank = {"overdue": 0, "soon": 1, "ok": 2, "unknown": 2}
    result = []
    for key in sorted(out):
        g = out[key]
        head = min(g["rows"], key=lambda r: (rank.get(r["status"], 2), not plan.get(r["service_type"], {}).get("interval_km")))
        months = [plan.get(r["service_type"], {}).get("interval_months") for r in g["rows"]]
        months = [m for m in months if m]
        # Same kilometres, different years (brake fluid 2, tyres 3, coolant 4): each row says its own.
        mixed = len({r["interval_text"] for r in g["rows"] if r["kind"] == "replace"}) > 1 and bool(g["km"] and g["km"] > 20000)
        g.update(mixed=mixed, status=head["status"], next_text=head["next_text"], interval_text=head["interval_text"],
                 km_pct=max((r["km_pct"] or 0 for r in g["rows"]), default=0),
                 time_pct=max((r["time_pct"] or 0 for r in g["rows"]), default=0),
                 replace=[r for r in g["rows"] if r["kind"] == "replace"],
                 check=[r for r in g["rows"] if r["kind"] == "check"],
                 months=min(months) if months else None)
        g["due"] = due(g["rows"], plan, logs or {}, bdate, bkm)
        g["logged"] = any(r["from_log"] for r in g["rows"])
        result.append(g)
    # A bigger service carries the smaller ones that fall on the same kilometres (40.000 includes the 20.000 one).
    for g in result:
        g["also"] = [r for o in result if o is not g and g["km"] and o["km"] and g["km"] % o["km"] == 0 for r in o["rows"]]
        g["also_km"] = sorted({o["km"] for o in result if o is not g and g["km"] and o["km"] and g["km"] % o["km"] == 0})
    result.sort(key=lambda g: rank.get(g["status"], 2))
    return result
