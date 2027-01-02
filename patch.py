"""Apply the theme to the official LeapMotor Mate image, then start it.

Runs as the container command. If anything here fails, Mate still boots with its stock look.
"""
import hashlib
import importlib.util
import os
import pathlib
import re
import shutil

THEME = pathlib.Path(__file__).parent
WEB = pathlib.Path("/app/web")

# Mate hardcodes its navy palette in inline styles, template CSS and chart scripts.
# Outputs never appear among the inputs, so running twice changes nothing.
COLORS = {
    "0f172a": "1f2229", "1e293b": "262930", "334155": "40454f", "475569": "7d8390",
    "64748b": "a3a9b3", "94a3b8": "a6abb3", "cbd5e1": "c6cad1", "e2e8f0": "e0e2e6",
    "f1f5f9": "eff0f2", "1a2438": "363a44", "111c2e": "323640", "0a1628": "20232a",
    "0a1220": "1f2229", "0a1424": "1f2229", "0b1220": "1f2229", "0b1526": "20232a",
    "060e1a": "21242b", "14b8a6": "2cc4b1",
}
# the same colours written as rgb()/rgba()
TRIPLES = {(148, 163, 184): "166,171,179", (20, 184, 166): "44,196,177", (51, 65, 85): "64,69,79",
           (30, 41, 59): "38,41,48", (15, 23, 42): "31,34,41"}
RGB = re.compile(r"(rgba?\()\s*(\d+)[\s,]+(\d+)[\s,]+(\d+)(\s*,\s*[\d.]+)?\s*\)")


def rgb(match):
    new = TRIPLES.get(tuple(int(match.group(i)) for i in (2, 3, 4)))
    return f"{match.group(1)}{new}{match.group(5) or ''})" if new else match.group(0)

HEX = re.compile("#(" + "|".join(COLORS) + ")", re.I)

# 24x24 stroke icons, named as Mate's menu entries; also one per Trips tile (by class).
NAV = {
    ".": '<path d="M13 3 4 14h7l-1 7 9-11h-7z"/>',
    "trips": '<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h8a3 3 0 0 0 0-6H8a3 3 0 0 1 0-6h8"/>',
    "map": '<path d="m9 4-6 2v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14"/>',
    "charges": '<path d="M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4"/>',
    "reev": '<path d="M4 21V5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v16M3 21h12M4 10h10M14 8h3l2 2v7a1.5 1.5 0 0 1-3 0v-3h-2"/>',
    "fuel": '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
    "costs": '<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M16 15h2"/>',
    "statistics": '<path d="M5 20v-8M12 20V4M19 20v-5"/>',
    "events": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "report": '<path d="M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6"/>',
    "battery": '<rect x="3" y="7" width="16" height="10" rx="2"/><path d="M22 11v2M7 10v4M11 10v4"/>',
    "maintenance": '<path d="M14.5 6.5a4 4 0 0 0 5 5L11 20a2.1 2.1 0 0 1-3-3l8.5-8.5a4 4 0 0 1-2-2zM14.5 6.5a4 4 0 0 1 4-3"/>',
    "commands": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v6M4 16l5.5-2.5M20 16l-5.5-2.5"/>',
    "scheduling": '<rect x="4" y="5" width="16" height="16" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
    "prepare-car": '<path d="M12 3v18M4 7.5l16 9M20 7.5l-16 9"/>',
    "navigation": '<path d="m12 3 7 18-7-4-7 4z"/>',
    "vehicle": '<path d="M5 17H3v-5l2-5h14l2 5v5h-2M3 12h18M9 17h6"/><circle cx="7" cy="17" r="2"/><circle cx="17" cy="17" r="2"/>',
    "wallbox": '<rect x="6" y="3" width="12" height="18" rx="3"/><path d="m13 8-3 5h4l-3 5"/>',
    "settings": '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>',
    "logout": '<path d="M14 4H6v16h8M10 12h11M18 8l4 4-4 4"/>',
}
TILES = {"t-dist": NAV["trips"], "t-trips": NAV["vehicle"], "t-eff": NAV["statistics"],
         "t-regen": NAV["battery"], "t-energy": NAV["."]}


def mask(paths):
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
           "stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'>"
           + paths.replace('"', "'") + "</svg>")
    return 'url("data:image/svg+xml,' + svg.replace("<", "%3C").replace(">", "%3E") + '")'


def icon_css():
    rules = [(f"html body .hero-tile.{c} .hero-ico", p) for c, p in TILES.items()]
    every = ",".join(s for s, _ in rules)
    before = ",".join(s + "::before" for s, _ in rules)
    out = [f"{every}{{font-size:0;line-height:0}}",
           f'{before}{{content:"";display:block;width:20px;height:20px;background:currentColor;'
           "-webkit-mask:var(--i) center/contain no-repeat;mask:var(--i) center/contain no-repeat}"]
    out += [f"{s}{{--i:{mask(p)}}}" for s, p in rules]
    return "\n".join(out) + "\n"


# Line icons theme.js puts where an element held nothing but an emoji.
GLYPHS = {
    "box": '<path d="M4 14h16v5H4zM4 14l3-8h10M17 6l3 8M10 17h4"/>',
    "door": '<path d="M5 21V8l7-5h7v18zM5 11h14M14 15h2"/>',
    "window": '<path d="M4 19V11l6-6h10v14zM4 12h16"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5 19 19M5 19l1.5-1.5M17.5 6.5 19 5"/>',
    "phone": '<rect x="7" y="3" width="10" height="18" rx="2"/><path d="M11 18h2"/>',
    "pin": '<path d="M12 21s7-6 7-11a7 7 0 0 0-14 0c0 5 7 11 7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16zM13 7l4 4"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m16 16 5 5"/>',
    "refresh": '<path d="M20 11a8 8 0 0 0-14-4L4 9M4 4v5h5M4 13a8 8 0 0 0 14 4l2-2M20 20v-5h-5"/>',
    "wait": '<path d="M12 3a9 9 0 1 0 9 9"/>',
    "clock": NAV["events"],
    "warn": '<path d="M12 3 22 20H2zM12 10v4M12 17h.01"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "unlock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.5-2"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "bolt": NAV["."], "plug": NAV["charges"], "battery": NAV["battery"], "gear": NAV["settings"],
    "chart": '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "map": NAV["map"], "trips": NAV["trips"], "car": NAV["vehicle"], "fuel": NAV["reev"], "wallet": NAV["costs"],
    "temp": '<path d="M10 14V5a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0z"/>',
    "snow": NAV["prepare-car"],
    "fire": '<path d="M12 3c1 4 6 5 6 11a6 6 0 0 1-12 0c0-2 1-4 3-5 0 2 1 3 2 3 1-3-1-5 1-9z"/>',
    "home": '<path d="M4 11 12 4l8 7v9H4zM10 20v-6h4v6"/>',
    "link": '<path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1"/>',
    "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l3 3"/>',
    "bell": '<path d="M6 17v-6a6 6 0 0 1 12 0v6l2 2H4zM10 21h4"/>',
    "save": '<path d="M5 4h11l3 3v13H5zM8 4v5h7V4M8 20v-6h8v6"/>',
    "cloud": '<path d="M7 18a4 4 0 0 1 0-8 6 6 0 0 1 11 2 3 3 0 0 1 0 6z"/>',
    "doc": NAV["report"],
    "more": '<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3"/>',
}


def glyph_css():
    out = [".mi{display:inline-block;width:1em;height:1em;margin-right:.15em;vertical-align:-.125em;background:currentColor;"
           "-webkit-mask:var(--i) center/contain no-repeat;mask:var(--i) center/contain no-repeat}",
           ".mi-dot{display:inline-block;width:.55em;height:.55em;border-radius:99px;margin-right:.4em;vertical-align:.08em}"]
    out += [f".mi-{n}{{--i:{mask(p)}}}" for n, p in GLYPHS.items()]
    return "\n".join(out) + "\n"


ROUTE_JSON = '''@app.get("/trips/{trip_id}/route.json")
async def trip_route_json(trip_id: int):
    return [[p["latitude"], p["longitude"]] for p in db_reader.get_trip_route(trip_id)]


'''

# speed, power, battery, altitude
CHART_COLORS = {"#38bdf8": "#5b8def", "#f87171": "#e5b35a", "#22c55e": "#34c759", "#c9975f": "#9aa0a6"}

LIVE_CARD = ("""<div class="card p-0 overflow-hidden mb-6" data-trip='{{ {"km": live.distance_km, "start_soc": live.start_soc, """
             """"soc": live.soc_now, "capacity": live.capacity_kwh | default(none), "points": live.points} | tojson }}'>""")


PAGE_OF_RESULTS = """more = False
    if limit > 0:                                   # totals stay those of the whole search
        more = offset + limit < len(ctx["trips"])
        ctx["trips"] = ctx["trips"][offset:offset + limit]
    response = templates.TemplateResponse(request, "partials/trips_search_results.html", ctx)
    response.headers["X-More"] = "1" if more else "0"
    return response"""


CATEGORY_ICONS = ("{'security': 'lock', 'doors': 'door', 'windows': 'window', 'charging': 'plug',"
                  " 'climate': 'temp', 'driving': 'car', 'commands': 'phone'}")


def category_icons():
    """The category pills of the Events log say what they are with an icon, not only a colour."""
    page = WEB / "templates" / "events.html"
    if page.exists():
        source = page.read_text()
        source = source.replace('name="kind" value="{{ k }}"', 'name="kind" data-g="{{ g }}" value="{{ k }}"')
        page.write_text(source.replace("{{ group_icons[g] }} {{ t('events_group_' ~ g) }}",
                                       "<i class=\"mi mi-{{ " + CATEGORY_ICONS + "[g] }}\" aria-hidden=\"true\"></i>"
                                       "{{ t('events_group_' ~ g) }}"))


def map_page():
    """The Map page on the theme's MapLibre, its places named, and one look for Mate's other small maps."""
    page = WEB / "templates" / "map.html"
    needs = ("tripTracks(segments)", "api/settings/map-trip-count", "api/settings/map-station-count", "last_position", "stations_top_n")
    if page.exists() and all(n in page.read_text() for n in needs):
        page.write_text((THEME / "map.html").read_text())
    swap("db_reader.py", [("    places.sort(key=lambda p: p[\"visits\"], reverse=True)\n    return places[:top_n]",
                           "    places.sort(key=lambda p: p[\"visits\"], reverse=True)\n"
                           "    sources = _place_sources()       # a frequent place says which one it is\n"
                           "    for p in places[:top_n]:\n"
                           "        near, address = _point_place(sources, _current_vehicle_id(), p[\"latitude\"], p[\"longitude\"])\n"
                           "        p[\"name\"] = near[\"name\"] if near else address and address[\"label\"]\n"
                           "    return places[:top_n]")])
    for path in (WEB / "templates").rglob("*.html"):
        text = path.read_text()
        new = re.sub(r"(?<!\|\| )L\.tileLayer\(('https://\{s\}\.tile\.openstreetmap)", r"(window.thTiles || L.tileLayer)(\1", text)
        if new != text:
            path.write_text(new)


def vehicle_page():
    """The Vehicle page as a car seen from above. Only over a partial that offers what ours reads:
    on another version the stock tiles stay."""
    part = WEB / "templates" / "partials" / "vehicle_status.html"
    if part.exists():
        source = part.read_text()
        # (our own file, on a restart, is replaced by the current one)
        if 'class="vh-hero"' in source or all(mark in source for mark in ("tyre_status(", "fan_top", "sunshade_pct", "vs.temps.cabin")):
            shutil.copyfile(THEME / "vehicle_status.html", part)


def car_state():
    """Lets the Vehicle page's picture know whether the car is charging, as the Overview's does."""
    main = WEB / "main.py"
    source = main.read_text()
    hook = ('templates.env.globals["theme_car"] = lambda: db_reader.get_latest_status() or {}\n'
            'templates.env.globals["theme_limit"] = lambda: db_reader.configured_charge_limit((db_reader.get_vehicle()[0] or {}).get("vin") or "")')
    found = re.search(r"^templates = Jinja2Templates\(.*\n", source, re.M)
    if found and hook not in source:
        main.write_text(source[:found.end()] + hook + "\n" + source[found.end():])


def events_in_pages():
    """The Events log 25 rows at a time, like the list of trips."""
    reader = WEB / "db_reader.py"
    source = reader.read_text()
    reader.write_text(source.replace("EVENTS_PART_ROWS = 1000", "EVENTS_PART_ROWS = 25"))
    lines = WEB / "templates" / "partials" / "events_lines.html"
    if lines.exists():
        source = lines.read_text()
        lines.write_text(source.replace('hx-trigger="intersect once" hx-swap="outerHTML"',
                                        'hx-trigger="intersect once" hx-swap="outerHTML swap:450ms"'))


def events_log():
    """The log's rows: the hour without seconds (they stay in its title), a trip told once, and no separator opening a line."""
    page, lines = WEB / "templates" / "events.html", WEB / "templates" / "partials" / "events_lines.html"
    if not page.exists() or not lines.exists():
        return
    text = page.read_text()
    text = text.replace("""  <p class="text-sm text-slate-400 mt-1">{{ t('events_subtitle') }}</p>\n""", "", 1)
    text = text.replace("""placeholder="🔍 {{ t('events_search_placeholder') }}\"""", """aria-label="{{ t('events_search_placeholder') }}" placeholder="{{ 'Buscar' if t('charges_title') == 'Cargas' else 'Search' }}\"""", 1)
    page.write_text(text)
    text = lines.read_text()
    twin = ("{% set told = e.kind == 'ready' and ev.lines|selectattr('e')|map(attribute='e')|selectattr('source', 'equalto', 'trip')"
            "|selectattr('hms', 'equalto', e.hms)|list %}")
    for old, new in (
            ("{%- else %}{% set e = p.e %}\n", "{%- else %}{% set e = p.e %}" + twin + "\n"),
            ('data-kind="{{ e.kind }}">', 'data-kind="{{ e.kind }}" data-on="{{ 1 if e.on else 0 }}">'),
            ("{{ e.hms }}</time>", "{{ e.hms[:5] }}</time>"),
            ("|round|int }}s{% else %}", "|round|int }}\u00a0s{% else %}"),
            ("{%- if e.distance_km is not none %}", "{%- if e.distance_km is not none and not told %}"),
            ("{%- if e.duration_min is not none %}", "{%- if e.duration_min is not none and not told %}"),
            ("{%- if e.soc_from is not none and e.soc_to is not none %}", "{%- if e.soc_from is not none and e.soc_to is not none and not told %}"),
            ("{{ e.soc_from|dec(1) }}% → {{ e.soc_to|dec(1) }}%", "{{ e.soc_from|round|int }}\u00a0% → {{ e.soc_to|round|int }}\u00a0%"),
            ("{{ e.energy_kwh|nice }} kWh", "{{ e.energy_kwh|dec(1) }} kWh"),
            ("{{ t('events_open_trip') }} →", "{{ t('events_open_trip') }}"), ("{{ t('events_open_charge') }} →", "{{ t('events_open_charge') }}")):
        text = text.replace(old, new, 1)
    lines.write_text(text)


def day_view():
    """The Events page opens on one day; Mate's log, untouched, is its second tab."""
    page = WEB / "templates" / "events.html"
    main = WEB / "main.py"
    if not page.exists():
        return
    html, source = page.read_text(), main.read_text()
    form = "<!-- Search, group pills and advanced filters"
    end = '<link rel="stylesheet" href="static/vendor/leaflet/leaflet.css">'
    mount = 'templates = Jinja2Templates('
    if form not in html or end not in html or mount not in source:
        if "theme-day-tabs" not in html:
            return
    (WEB / "theme_day.py").write_text((THEME / "theme_day.py").read_text())
    (WEB / "templates" / "partials" / "theme_day.html").write_text((THEME / "day.html").read_text())
    if "theme-day-tabs" not in html:
        tabs = ('<div class="theme-day-tabs" role="tablist"><button type="button" role="tab" data-tab="day">Día</button>'
                '<button type="button" role="tab" data-tab="log">Registro</button></div>\n'
                '<div data-pane="day">{{ theme_day(request) }}</div>\n<div data-pane="log">\n')
        page.write_text(html.replace(form, tabs + form, 1).replace(end, "</div>\n" + end, 1))
    if "theme_day.install" not in source:
        lines = source.split("\n")
        at = next(i for i, line in enumerate(lines) if line.startswith(mount))
        lines.insert(at + 1, "import theme_day; theme_day.install(templates)")
        main.write_text("\n".join(lines))


def release_cable():
    """The charge-port cable release, which Mate keeps on the Charges page, among the Commands too.
    Same command, same question, and only on the cars Mate offers it for."""
    path = WEB / "templates" / "partials" / "cmd_grid.html"
    text = path.read_text()
    needle = """t('btn_preheat'),        t('btn_on')) }}"""
    if needle in text and 'action_tile("unlock_charger"' not in text:
        tile = """
      {% if unlock_charger_shown %}{{ action_tile("unlock_charger", ico.mdi('ev-plug-type2'), t('btn_unlock_charger'), t('btn_unlock_cable'), t('unlock_charger_confirm')) }}{% endif %}"""
        path.write_text(text.replace(needle, needle + tile, 1))


def curve_legend():
    """The consumption-by-temperature legend names the dashed curve with a bare dash beside a square.
    Name it, and draw its mark as the dashed line it is."""
    path = WEB / "templates" / "partials" / "statistics" / "_efftemp.html"
    if not path.exists():
        return
    text = path.read_text()
    old = "text: ds.isCurve ? '\u2504' : item.text, strokeStyle: color, lineWidth: 1, lineDash: [], hidden: false,"
    new = ("text: ds.isCurve ? (/Estad\u00edsticas/.test(document.title) ? 'Consumo t\u00edpico' : 'Typical') : item.text,\n"
           "                pointStyle: ds.isCurve ? 'line' : 'circle', strokeStyle: color, lineWidth: ds.isCurve ? 2 : 0,\n"
           "                lineDash: ds.isCurve ? [4, 3] : [], hidden: false,")
    if old in text:
        text = text.replace(old, new).replace("labels: { boxWidth: 9, boxHeight: 9,", "labels: { boxWidth: 18, boxHeight: 8, usePointStyle: true, pointStyleWidth: 18,")
        path.write_text(text)


def chart_height():
    """Charts tab: with one or two quantities Mate draws them 100 px tall; give them the room."""
    path = WEB / "templates" / "partials" / "statistics" / "_chart.html"
    if not path.exists():
        return
    text = path.read_text()
    old = "left: lines[0].key, right: null });"
    new = "left: lines[0].key, right: null, rows: D.bands.length === 1 ? 10 : D.bands.length === 2 ? 6 : 4 });"
    if old in text:
        path.write_text(text.replace(old, new))


def service_plan():
    """Maintenance, whole: the plan by visit, one dialog for each thing that is written, and the history."""
    page, whole, code = WEB / "templates" / "partials" / "maintenance_content.html", WEB / "templates" / "maintenance.html", WEB / "maintenance.py"
    if not page.exists() or not whole.exists():
        return
    html, source, rows = page.read_text(), code.read_text(), '"rows": items,'
    # Mate's page must still have every piece ours takes the place of; on a restart it is ours already
    keys = ("api/maintenance/visit", "api/maintenance/event", "api/maintenance/event/delete", "api/maintenance/tyre-prior", "api/maintenance/unlog",
            "api/maintenance/baseline", "maint.baseline_explicit", "maint.verified", "tyres.season_disp", "tyres.prior_winter_input", "e.item_labels", "event_kinds")
    if "mt-now" not in html and (any(k not in html for k in keys) or rows not in source):
        return
    if "theme_maint" not in source:
        code.write_text(source.replace(rows, rows + ' "groups": __import__("theme_maint").groups(items, pack["items"], logs, bdate, bkm),', 1))
    (WEB / "theme_maint.py").write_text((THEME / "theme_maint.py").read_text())
    (page.parent / "theme_maint.html").write_text((THEME / "maint.html").read_text())
    page.write_text((THEME / "maint_content.html").read_text())
    whole.write_text((THEME / "maint_page.html").read_text())


def vehicle_title():
    """Vehicle: its subtitle only listed what is on the page, and said "live" also when the car was not answering."""
    page = WEB / "templates" / "vehicle.html"
    old = """  <p class="text-slate-400 text-sm">{{ t('vehicle_subtitle') }}</p>\n"""
    if page.exists() and old in page.read_text():
        page.write_text(page.read_text().replace(old, "", 1))


def overview_car():
    """Overview: what is open over the car, what it is charging under it, the energy on the battery bar."""
    partials = WEB / "templates" / "partials"
    for name in ("hero_state", "hero_charge"):
        (partials / f"theme_{name}.html").write_text((THEME / f"{name}.html").read_text())
    page = partials / "overview_hero.html"
    html = page.read_text()
    for start, end, new in (
            ('    <div class="absolute inset-x-0 top-0 flex', "    {# Cache-bust the composed car image",
             '    {% include "partials/theme_hero_state.html" %}\n\n'),
            ("  {% if charging %}\n  <!-- Charging: energy", "  <!-- State word -->",
             '  {% if charging or plug %}{% include "partials/theme_hero_charge.html" %}{% endif %}\n\n')):
        if start in html and end in html.split(start, 1)[1]:
            head, rest = html.split(start, 1)
            html = head + new + end + rest.split(end, 1)[1]
    was = "  <!-- State word -->\n  {% if status %}"
    if "theme_hero_charge" in html:              # said once: the line above already says it
        html = html.replace(was, was.replace("if status", "if status and not (charging or plug)"), 1)
    page.write_text(html)
    card = partials / "status_card.html"
    html = card.read_text()
    was = '<div class="soc-bar h-3 rounded-full"'
    if was in html:
        card.write_text(html.replace(was, '<div class="soc-bar h-3 rounded-full{% if status.charging %} filling{% endif %}"', 1))
    # the charge limit on this bar too, as on Charges
    (partials / "theme_charge_limit.html").write_text((THEME / "charge_limit.html").read_text())
    html = card.read_text()
    bar, end = '<div class="w-full bg-slate-700 rounded-full h-3 {% if battery', "{# #200"
    est = '    <div class="text-left text-[11px] text-slate-400 leading-none">'
    main = WEB / "main.py"
    source = main.read_text()
    was = '"partials/status_card.html", _ctx(\n        status=status, vehicle=vehicle,\n'
    if bar in html and end in html and was in source and "theme_charge_limit" not in html:
        html = html.replace(bar, bar.replace('"w-full', '"cl-src w-full'), 1)
        html = html.replace(end, '{% set page_bar = true %}{% include "partials/theme_charge_limit.html" %}\n\n' + end, 1)
        html = html.replace(est, est.replace("<div ", '<div id="cl-est" data-full="{{ dist_val(ests.full_est.km) }}" '), 1)
        card.write_text(html)
        main.write_text(source.replace(was, was + '        charge_limit=db_reader.configured_charge_limit((vehicle or {}).get("vin") or ""),\n', 1))


def prep_pages():
    """Prepare the car and Scheduling share one list of preparations: both become ours, or both stay Mate's."""
    templates, main = WEB / "templates", (WEB / "main.py").read_text()
    partials = templates / "partials"
    page, plan, rows = templates / "prepare_car.html", templates / "scheduling.html", partials / "prepare_car_list.html"
    charge, climate = partials / "charge_schedule.html", partials / "climate_schedule.html"
    if not all(f.exists() for f in (page, plan, rows, charge, climate)):
        return
    needs = ("api/prepare-car/now", "api/prepare-car/off", "ready_cfg", "wins_stops", "ac_mode")
    first = ("api/prepare-car/schedules", "set_id")                 # Mate's page, before ours took its place
    routes = ('"/api/charge-schedule"', '"/api/climate-schedule"', '"/api/prepare-car/schedule"', '"/api/prepare-car/schedule/delete"', '"unread": True', '"every": sched', 'env.globals["theme_limit"]')
    text = page.read_text()
    if (("theme_prep_js" not in text and any(n not in text for n in needs + first))      # ours already there: a restart
            or any(n not in main for n in routes) or any(n not in charge.read_text() for n in ("start_time", "end_time", "soc_limit", 'name="days"', "d.cycles"))):
        return                                   # Mate changed what the pages are made of: its own stay
    for ours, name in (("dialog", "theme_dialog"), ("charge_limit", "theme_charge_limit"), ("prep_macros", "theme_prep_macros"), ("prep_js", "theme_prep_js")):
        (partials / f"{name}.html").write_text((THEME / f"{ours}.html").read_text())
    page.write_text((THEME / "prepare_car.html").read_text())
    plan.write_text((THEME / "scheduling.html").read_text())
    rows.write_text((THEME / "prep_list.html").read_text())


PLACE_DELETE = '''@app.post("/api/settings/charging-places/delete", response_class=HTMLResponse)
async def theme_delete_charging_place(request: Request):
    form = await request.form()
    try:
        place, vehicle = int(form.get("id")), int(form.get("vehicle_id"))
    except (TypeError, ValueError):
        return HTMLResponse("", status_code=400)
    with db_reader._conn_rw() as db:
        gone = db.execute("DELETE FROM charging_places WHERE id=? AND vehicle_id=?", (place, vehicle)).rowcount
        if gone:   # SQLite gives the number of a deleted place to the next one: its charges must not become the new place's
            db.execute("UPDATE charges SET charging_place_id=-charging_place_id WHERE charging_place_id=? AND vehicle_id=?", (place, vehicle))
    return HTMLResponse("", status_code=200 if gone else 404)


'''


def costs_page():
    """Charging prices: one row per type, saved as it changes; bands and places are rows with a dialog."""
    page, main = WEB / "templates" / "costs.html", WEB / "main.py"
    needs = ("api/settings/prices", "api/costs/mode", "api/costs/tou", "cost_modes", "tou_bands_json", "price_home_kwh")
    if not page.exists() or any(n not in page.read_text() for n in needs):
        return                                   # Mate changed what the page is made of: its own stays
    (WEB / "templates" / "partials" / "theme_dialog.html").write_text((THEME / "dialog.html").read_text())
    page.write_text((THEME / "costs.html").read_text())
    # the map for a new place opens where the car is; without this it opens on the whole country
    text, old = main.read_text(), 'page="costs", vehicle=vehicle,\n'
    if old in text:
        text = text.replace(old, 'page="costs", vehicle=vehicle, status=db_reader.get_latest_status(),\n', 1)
    # Mate can add and edit a place but not delete it; charges keep their own copy of its name and price
    mark = '@app.post("/api/settings/charging-places", response_class=HTMLResponse)\n'
    if mark in text and "charging-places/delete" not in text:
        text = text.replace(mark, PLACE_DELETE + mark, 1)
    main.write_text(text)


NAV_PLACES = '''@app.get("/api/nav/places", response_class=JSONResponse)
async def theme_nav_places(q: str = ""):
    import asyncio
    import theme_nav
    try:
        found = await asyncio.get_event_loop().run_in_executor(None, theme_nav.places, q)
    except Exception as e:  # noqa: BLE001
        return JSONResponse({"error": str(e)}, status_code=502)
    return JSONResponse({"places": found})


'''


def trip_page():
    """One trip, on a page of our own. A car with a generator, or a Mate whose trip page is made of other pieces, keeps Mate's."""
    page, chart, main = WEB / "templates" / "trip_detail.html", WEB / "templates" / "partials" / "trip_profile_chart.html", WEB / "main.py"
    needs = ("/convert-ec", "/revert-ec", "/calc-elevation", "/note", "/similar", "/route.gpx", "partials/trip_place_lines.html", "trip.route_segments",
             "trip.merge_pauses", "trip.additional_segment_notes", 'name="drive_mode"', 'name="one_pedal"', 'name="classification"',
             'name="purpose"', 'name="business_partner"', "points_js='coords'")
    if not page.exists() or not chart.exists() or any(n not in page.read_text() for n in needs) or "points_js" not in chart.read_text():
        return
    source = main.read_text()
    was = 'templates.TemplateResponse(request, "trip_detail.html", _ctx('
    ours = 'templates.TemplateResponse(request, "trip_detail.html" if db_reader.is_reev_car() else "theme_trip.html", _ctx('
    if source.count(was) + source.count(ours) != 1 or "/api/trips/{trip_id}/places" not in source or "def is_reev_car" not in (WEB / "db_reader.py").read_text():
        return
    (WEB / "templates" / "theme_trip.html").write_text((THEME / "trip_page.html").read_text())
    (WEB / "templates" / "partials" / "theme_dialog.html").write_text((THEME / "dialog.html").read_text())
    main.write_text(source.replace(was, ours, 1))


def trip_joins():
    """Joining two trips: the day's list stays as it is, with a button between the ones that can be one."""
    partials, main = WEB / "templates" / "partials", WEB / "main.py"
    day, preview, page, row = partials / "trips_calendar_day_content.html", partials / "merge_preview.html", WEB / "templates" / "trips.html", partials / "trip_row.html"
    mount = "templates = Jinja2Templates("
    if not all(f.exists() for f in (day, preview, page, row)):
        return
    html, source, reader = day.read_text(), main.read_text(), (WEB / "db_reader.py").read_text()
    def own():
        (WEB / "theme_trips.py").write_text((THEME / "theme_trips.py").read_text())
        for ours, name in (("trip_joins.html", "theme_joins.html"), ("trip_join.html", "theme_join.html"), ("dialog.html", "theme_dialog.html"), ("trip_join_preview.html", "merge_preview.html")):
            (partials / name).write_text((THEME / ours).read_text())
    if "theme_joins(" in html:
        return own()                             # a restart: only our own pieces may have changed
    toggle = re.compile(r"[ \t]*\{% if day is defined and day %\}\s*<button type=\"button\"\s+hx-get=\"api/trips/calendar/day\?.*?</button>\s*\{% endif %\}\n", re.S)
    pairs = re.compile(r"(\{% if merge_mode %\}\n)\{#.*?\n\{% else %\}\n(\{% include \"partials/trips_grouped_rows.html\" %\})", re.S)
    needs = (len(toggle.findall(html)) == 1, len(pairs.findall(html)) == 1, 'id="merge-modal"' in page.read_text(), "{% endblock %}" in page.read_text(),
             "g.stop_min" in preview.read_text(), "/api/trips/merge-route.svg" in source, '"/api/trips/unmerge"' in source, "api/trips/unmerge" in row.read_text(),
             mount in source, "def get_mergeable_pairs(gap_min" in reader, "TRIP_MERGE_GAP_MAX = 90" in reader)
    if not all(needs):
        return                                   # Mate joins trips another way: its own stays
    button = """    {% set joins = theme_joins(trips) if day is defined and day else {} %}
    {% if joins %}<button type="button" class="tj-open" aria-pressed="{{ 'true' if merge_mode else 'false' }}" hx-get="api/trips/calendar/day?year={{ year }}&month={{ month }}&day={{ day }}{% if not merge_mode %}&merge=1&gap=90{% endif %}" hx-target="#trips-day-drawer" hx-swap="innerHTML" hx-sync="#trips-day-drawer:replace">{% if t('charges_title') == 'Cargas' %}{{ 'Terminar' if merge_mode else 'Unir trayectos' }}{% else %}{{ 'Done' if merge_mode else 'Join trips' }}{% endif %}</button>{% endif %}
"""
    html = toggle.sub(lambda m: button, html)
    html = pairs.sub(lambda m: "{% if merge_mode and joins %}\n{% include \"partials/theme_joins.html\" %}\n{% else %}\n" + m.group(2), html)
    own()
    # a joined trip says of how many pieces it is, in words
    line = re.sub(r"\{% if trip\.is_merged %\}<span [^\n]*?</span>\{% endif %\}", "", row.read_text(), count=1)
    row.write_text(line.replace("{% if trip.is_merged %} · {{ t('driving_only') }}{% endif %}", "{% if trip.is_merged %} · {{ trip.merged_count }} {{ t('merge_segments') }}{% endif %}", 1).replace("\u21a9\ufe0f {{ t('unmerge_btn') }}", "{{ t('unmerge_btn') }}", 1))
    day.write_text(html)
    text = page.read_text()
    at = text.rindex("{% endblock %}")
    page.write_text(text[:at] + '{% include "partials/theme_join.html" %}\n' + text[at:])
    if "theme_trips.install" not in source:
        lines = source.split("\n")
        at = next(i for i, line in enumerate(lines) if line.startswith(mount))
        lines.insert(at + 1, "import theme_trips; theme_trips.install(templates)")
        source = "\n".join(lines)
        was = "    svg = _route_svg(db_reader.get_merge_preview_route(a, b), w=260, h=120)\n"
        main.write_text(source.replace(was, was + "    svg = svg.replace('#e63946', '#4f7df0').replace('stroke=\"#ffffff\"', 'stroke=\"none\"')\n", 1))


def trips_apart():
    """The kilometres no trip holds: one line under the month, not a box inside its calendar."""
    page = WEB / "templates" / "partials" / "trips_calendar_month.html"
    if not page.exists():
        return
    html = page.read_text()
    box = re.compile(r"  \{% if offline and offline\.count %\}\s*<div id=\"trips-offline-month\".*?</div>\s*</div>\s*\{% endif %\}\n", re.S)
    drawer = html.find('id="trips-day-drawer"')
    if len(box.findall(html)) != 1 or drawer < 0:
        return
    line = """{% if offline and offline.count %}<p id="trips-offline-month">{% if t('charges_title') == 'Cargas' %}Además, {{ offline.total_km | dist(0) }} sin conexión que no se pueden asignar a ningún trayecto.{% else %}{{ offline.total_km | dist(0) }} more were driven out of contact and belong to no trip.{% endif %}</p>{% endif %}
"""
    html = box.sub("", html)
    at = html.rfind("<", 0, html.find('id="trips-day-drawer"'))
    page.write_text(html[:at] + line + "  " + html[at:])


def navigation_page():
    """Navigation: one place is chosen and one bar sends it. Everything it stands on is checked before anything is written."""
    page, main = WEB / "templates" / "navigation.html", WEB / "main.py"
    route = '@app.get("/api/nav/geocode", response_class=JSONResponse)\n'
    context = 'page="navigation", vehicle=vehicle, status=status,\n'
    ours = context.replace("status=status,", 'status=status, nav_mine=__import__("theme_nav").mine(),')
    if not page.exists() or any(n not in page.read_text() for n in ("api/nav/chargers", "api/nav/send")):
        return
    source = main.read_text()
    if 't("nav_sent")' not in source:                 # how the page knows that a send went well
        return
    for name, marks in (("db_reader.py", ("def charging_places_context", "def get_frequent_places")), ("geocode.py", ("def _get(", "def geocode("))):
        if any(m not in (WEB / name).read_text() for m in marks):
            return
    if source.count(route) != 1 or source.count(context) + source.count(ours) != 1:
        return
    if "theme_nav_places" not in source:
        source = source.replace(route, NAV_PLACES + route, 1)
    main.write_text(source.replace(context, ours, 1))
    (WEB / "theme_nav.py").write_text((THEME / "theme_nav.py").read_text())
    (WEB / "templates" / "partials" / "theme_dialog.html").write_text((THEME / "dialog.html").read_text())
    page.write_text((THEME / "navigation.html").read_text())


# what Mate's own Settings page is made of. If a version adds or drops any of these, its page stays: a setting must not vanish unseen
SETTINGS_ROUTES = """
    api/account/factory-reset api/account/logout api/auto-backup/last api/auto-backup/run api/diagnostics/bundle api/diagnostics/logs
    api/diagnostics/missed-charges api/export/charges.csv api/export/database api/export/trips.csv api/import/database api/measured-capacity
    api/poll-settings api/polling-card api/settings/abrp api/settings/abrp/status api/settings/advanced api/settings/auto-backup api/settings/capacity
    api/settings/charge-detect api/settings/charger-locator api/settings/charger-locator/backfill api/settings/charger-locator/map-threshold
    api/settings/charger-locator/test api/settings/cloud-import api/settings/currency api/settings/desktop-autostart api/settings/desktop-remove
    api/settings/elevation api/settings/geocoder api/settings/ha api/settings/home-charges-default api/settings/language api/settings/mqtt
    api/settings/mqtt/status api/settings/mqtt/test api/settings/ntfy api/settings/ntfy/status api/settings/ntfy/test api/settings/outside-temp
    api/settings/password api/settings/password/clear api/settings/pin api/settings/retention api/settings/timezone api/settings/trip-defaults
    api/settings/ui-state api/settings/units api/settings/wallbox api/settings/wallbox-auto-home api/settings/wallbox-keywords
    api/settings/wallbox-profiles api/wallbox/entities api/wallbox/status api/wallbox/test
""".split()
SETTINGS_FIELDS = """
    abrp_enabled abrp_token auto_backup_dir auto_backup_enabled auto_backup_hour auto_backup_keep auto_backup_key battery_capacity_kwh battery_nominal_kwh
    charge_dc_min_kw charge_detect_min_a charge_reconstruct_min_pct charger_locator charger_locator_ocm_key charger_locator_tomtom_key cloud_import_from
    cloud_import_trips confirm currency default_drive_mode default_one_pedal desktop_autostart elevation_enabled file geocoder_key geocoder_provider
    ha_token ha_url language map_station_min_sessions mqtt_broker mqtt_discovery mqtt_enabled mqtt_pass mqtt_port mqtt_prefix mqtt_tls mqtt_tls_insecure
    mqtt_user ntfy_enabled ntfy_groups ntfy_server ntfy_token ntfy_topic outside_temp_enabled password password2 pin pin2 place_lookup
    place_lookup_present poll_driving poll_parked positions_retention_days soh_temp_min_c timezone trip_weather_enabled unit_system vampire_min_drop_pct
    vampire_min_hours vin wallbox_auto_home wallbox_enabled wb_keywords
""".split()


def settings_page():
    """Settings: groups by what they are for; a switch saves as it changes, several fields open a dialog."""
    page, partials = WEB / "templates" / "settings.html", WEB / "templates" / "partials"
    box = partials / "home_default_box.html"
    if not page.exists() or not box.exists():
        return
    text = page.read_text()
    if "theme_settings" not in text:             # ours already there: a restart
        text += box.read_text()
        if (set(re.findall(r"""["'](api/[^"'?]+)""", text)) != set(SETTINGS_ROUTES)
                or set(re.findall(r'name="([^"{]+)"', text)) != set(SETTINGS_FIELDS)):
            return
    (partials / "theme_dialog.html").write_text((THEME / "dialog.html").read_text())
    (partials / "theme_settings_js.html").write_text((THEME / "settings_js.html").read_text())
    page.write_text((THEME / "settings.html").read_text())


def battery_page():
    """Battery health: the pack's size and what it loses parked, as two cards told in the same order."""
    files = {"battery.html": "battery.html", "partials/battery_health.html": "battery_health.html", "partials/battery_vampire.html": "battery_parked.html"}
    main, reader = (WEB / "main.py").read_text(), (WEB / "db_reader.py").read_text()
    # asked of the code that answers, never of the pages written over
    routes = ('@app.get("/api/battery-health"', '@app.get("/api/battery-vampire"', "last_full=db_reader.get_last_full_charge()", '"partials/battery_health.html"', '"partials/battery_vampire.html"')
    keys = ('"points": points', '"nominal_kwh"', '"sample_count"', '"excluded_count"', '"window_count"', '"latest_capacity_kwh"', '"latest_soh_pct"', '"exclude_reason"',
            '"typical_pct_per_day"', '"measurable_count"', '"below_threshold"', '"rejected"', '"drop_pct"', '"min_drop_pct"')
    if any(r not in main for r in routes) or any(k not in reader for k in keys) or any(not (WEB / "templates" / n).exists() for n in files):
        return
    for name, ours in files.items():
        (WEB / "templates" / name).write_text((THEME / ours).read_text())
    # the last full charge opens from here, and its page leads back
    mark, back = "\n_BACK_PAGES = (\n", '    (re.compile(r"battery"), "nav_battery"),\n'
    if main.count(mark) == 1 and back not in main:
        main = main.replace(mark, mark + back, 1)
    # Settings offers the measured size only once the health figure itself would show
    main = main.replace('measured_capacity=db_reader.get_battery_health().get("latest_capacity_kwh"),',
                        'measured_capacity=(lambda h: h.get("latest_capacity_kwh") if h.get("sample_count", 0) >= 3 else None)(db_reader.get_battery_health()),')
    (WEB / "main.py").write_text(main)


def stats_pages():
    """Statistics: three tabs. Totals told like a monthly report, the car's energy inside Consumption, and each
    month a way into its own report. All of it or none: the three pages share their tabs."""
    files = {"statistics.html": "stats_totals.html", "statistics_consumption.html": "stats_consumption.html",
             "partials/statistics/_tabs.html": "stats_tabs.html", "partials/theme_stats_split.html": "stats_split.html",
             "partials/cumulative_summary.html": "stats_split.html", "partials/plugin_consumption.html": "stats_weeks.html",
             "partials/consumption_rank.html": "stats_weeks.html"}
    main, reader = (WEB / "main.py").read_text(), (WEB / "db_reader.py").read_text()
    shared = WEB / "templates" / "partials" / "energy_breakdown.html"
    energy = '    return _stats_tab(request, "statistics_energy.html", "energy", {})'
    months = '    return _stats_tab(request, "statistics_months.html", "months", _stats_months())'
    go = '    return RedirectResponse(request.headers.get("x-ingress-path", "") + "/statistics%s")'
    needs = [f'@app.get("/api/{r}"' for r in ("plugin-consumption", "consumption-rank", "cumulative-summary", "energy-since-charge", "energy-period")]
    needs += ['_ctx(pc=pc)', '_ctx(cr=slot["data"])', '_ctx(cs=slot["data"])', '"statistics.html", "totals"', '"statistics_consumption.html", "consumption"']
    keys = ("def _collect_monthly_buckets", '"charge_count_priced"', '"best_efficiency"' if '"best_efficiency"' in reader else "AS best_efficiency", "def get_efficiency_vs_temp", "def cost_per_100km")
    if (any(n not in main for n in needs) or any(k not in reader for k in keys) or not shared.exists() or not (WEB / "theme_overview.py").exists()
            or not ((energy in main and months in main) or go % "/consumption" in main)
            or any(not (WEB / "templates" / n).exists() for n in files if "theme_" not in n)):
        return
    for name, ours in files.items():
        (WEB / "templates" / name).write_text((THEME / ours).read_text())
    # Trips and Mate's own report use this card too: only the one Consumption asks for is ours
    mark, text = "{% if request.headers.get('hx-target') == 'sk-split' %}{% include 'partials/theme_stats_split.html' %}{% else %}", shared.read_text()
    if mark not in text:
        shared.write_text(mark + text + "{% endif %}")
    (WEB / "main.py").write_text(main.replace(energy, go % "/consumption").replace(months, go % ""))


def report_page():
    """Monthly report: driving and charging as two cards told in the same order, and the month's map."""
    page, partial = WEB / "templates" / "report.html", WEB / "templates" / "partials" / "report_driving_energy.html"
    needs = ("api/report-driving?month=", "r.daily", "r.price_cov", "elec_cost_driven", "r.month_empty")
    if not page.exists() or not partial.exists() or any(n not in page.read_text() for n in needs):
        return                                   # Mate changed what the page is made of: its own stays
    page.write_text((THEME / "report.html").read_text())
    partial.write_text((THEME / "report_energy.html").read_text())
    # each day's charged energy, for the chart of a month whose charges have no price
    reader, old = WEB / "db_reader.py", '        b["charge_kwh"]   += kwh\n'
    new = old + ('        _day = b["_days"].setdefault(dt.day, {"km": 0.0, "cost": 0.0})\n'
                 '        _day["kwh"] = _day.get("kwh", 0.0) + kwh\n')
    text = reader.read_text()
    if text.count(old) == 1 and new not in text:
        reader.write_text(text.replace(old, new, 1))


def wallbox_page():
    """Wallbox, whole: now, what reaches the battery and the home charges as rows into their own page. All of it or none."""
    folder, main = WEB / "templates", (WEB / "main.py").read_text()
    files = {"wallbox.html": ("wallbox.html", ("api/wallbox/live", "configured")),
             "partials/wallbox_live.html": ("wallbox_live.html", ("car_plugged", "wb.power_kw", "wb.energy_kwh", "wb.max_power_unit")),
             "partials/wallbox_control.html": ("wallbox_control.html", ("cfg.value", "cfg.step", "api/wallbox/max-current", "applied"))}
    old, extra = '        page="wallbox", vehicle=vehicle,\n', "        tree=_wallbox_sessions_grouped(), totals=_wallbox_totals(),\n"
    if old + extra not in main and (
            main.count(old) != 1 or any(n not in main for n in ("def _wallbox_sessions_grouped() -> list", "def _wallbox_totals() -> dict", '@app.get("/api/wallbox/control"'))
            or any(k not in (WEB / "db_reader.py").read_text() for k in ('"counted": counted, "skipped": skipped', "def wallbox_session_energy"))
            or any(not (folder / n).exists() or any(k not in (folder / n).read_text() for k in keys) for n, (_, keys) in files.items())):
        return
    for name, (ours, _) in files.items():
        (folder / name).write_text((THEME / ours).read_text())
    # a charge opened from here leads back here
    mark, back = "\n_BACK_PAGES = (\n", '    (re.compile(r"wallbox"), "nav_wallbox"),\n'
    if main.count(mark) == 1 and back not in main:
        main = main.replace(mark, mark + back, 1)
    if old + extra not in main:
        main = main.replace(old, old + extra, 1)
    (WEB / "main.py").write_text(main)


def overview_page():
    """Overview, whole: car and battery in one block with its tyres, last charge, place and the Trips rows. All of it or
    Mate's own (with the smaller changes made before), so a new version never shows half of each."""
    folder = WEB / "templates"
    parts = {"status_card": ("status", ("range_estimates(", "absent_temps()", "status.data_age_s", "car_resp", "battery_price", "theme_charge_limit")),
             "link_pill": ("link", ("data_link.red", "data_link.amber", "data_link.retry_local", "data_link.bad_creds")),
             "v2l_card": ("v2l", ("v2l.active", "v2l.battery_w", "v2l.load_wh"))}
    page, hero, reader = folder / "overview.html", folder / "partials" / "overview_hero.html", (WEB / "db_reader.py").read_text()
    if not page.exists() or not hero.exists() or any(not (folder / "partials" / f"{n}.html").exists() for n in parts):
        return
    html, car = page.read_text(), hero.read_text()
    if '<div id="ov">' in html:               # a restart: the page is ours already, its pieces may be newer
        for name, (ours, _) in parts.items():
            (folder / "partials" / f"{name}.html").write_text((THEME / f"overview_{ours}.html").read_text())
        (folder / "partials" / "theme_recent.html").write_text((THEME / "overview_trips.html").read_text())
        return
    marks = ['<div class="mb-6 flex flex-wrap items-start justify-between gap-3">', "  <!-- Status card", "  <!-- Vehicle hero", "  <!-- Last charge -->",
             "  <!-- Map (last known position) -->", '    <link rel="stylesheet" href="static/vendor/leaflet/leaflet.css"/>', "    {# The marker follows the car.", "  <!-- Recent trips -->", "\n</div>\n\n<script>\n// Quick-command"]
    at = [html.find(m) for m in marks]
    body = '    <div id="hero-cmd-result"'
    if (-1 in at or at != sorted(at) or body not in html or "theme_last_charge" not in html or "theme_hero_state" not in car
            or any(k not in (folder / "partials" / f"{n}.html").read_text() for n, (_, keys) in parts.items() for k in keys)
            or any(k not in reader for k in ("def charge_energy_view", "def tyre_status", "_TYRE_CORNERS", "def _current_vehicle_id"))):
        return
    for name, (ours, _) in parts.items():
        (folder / "partials" / f"{name}.html").write_text((THEME / f"overview_{ours}.html").read_text())
    (folder / "partials" / "theme_recent.html").write_text((THEME / "overview_trips.html").read_text())
    head = """<header class="ov-title">
  <h1>{{ t('overview_title') }}</h1>
  <p>{{ vehicle.car_type if vehicle else 'LeapMotor' }}{% if status %}, {{ t('last_seen')|lower }} <span id="ov-when"{% if status.data_age %} class="late"{% endif %}>{{ ago(status.data_age_s if status.data_age_s is not none else status.last_seen_s) }}</span>{% endif %}</p>
</header>
{% if data_link %}<div id="link-pill" hx-get="api/link-pill" hx-trigger="every 30s" hx-swap="innerHTML">{% include "partials/link_pill.html" %}</div>{% endif %}

<div id="ov">

"""
    battery = """  <div class="card" id="status-card" hx-get="api/status-card" hx-trigger="every 30s" hx-swap="innerHTML">
    {% include "partials/status_card.html" %}
  </div>

"""
    place = """  <section class="ov-card ov-place">
    <div class="ov-head"><h2>{{ t('last_position') }}</h2><a href="map">{{ 'Ver mapa' if t('charges_title') == 'Cargas' else t('nav_map') }}</a></div>
"""
    leaflet = html[at[5]:at[6]]
    was = ('      <div class="stat-label mb-3">', '      <div id="map" class="w-full rounded-lg" style="height:280px"></div>')
    if any(w not in leaflet for w in was) or '<div id="map-empty"' not in leaflet:
        return
    start, end = leaflet.index(was[0]), leaflet.index(was[1])
    leaflet = leaflet[:start] + '      <span id="map-when" hidden></span>\n      <div id="map"></div>' + leaflet[end + len(was[1]):]
    empty = leaflet.index("\n", leaflet.index('<div id="map-empty"'))
    leaflet = leaflet[:empty] + "\n      <p class=\"ov-empty\">{{ 'Todavía no se sabe dónde está.' if t('charges_title') == 'Cargas' else t('waiting_data') }}</p>\n    </div>\n"
    script = html[at[6]:at[7]].rstrip()
    script = script[:script.rindex("</div>")] + "</section>\n\n"
    v2l = '    {% if v2l %}<div id="ov-v2l" hx-get="api/v2l-card" hx-trigger="every 10s" hx-swap="innerHTML">{% include "partials/v2l_card.html" %}</div>{% endif %}\n'
    html = (html[:at[0]] + head + html[at[2]:at[3]].split('  <section id="ov-car"')[0].replace(body, v2l + body, 1) + battery
            + '  <section class="ov-card ov-charge">{{ theme_charges_card() }}</section>\n\n' + place + leaflet + script
            + '  {% include "partials/theme_recent.html" %}\n' + html[at[8]:])
    page.write_text(html)
    line = '<svg class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>'
    lock = "M7 11h10a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2zM8 11V8a4 4 0 0 1 "
    for old, new in (("ico.mdi('lock-open')", lock + "7.6-1.7"), ("ico.mdi('lock')", lock + "8 0v3"),
                     ("ico.mdi('car-back')", "M5 12l2-6h10l2 6M4 12h16v6H4zM9 15h6"), ("ico.mdi('car-side')", "M4 14 9 5h11v9zM3 19h18")):
        car = car.replace(old, "'" + line % new + "'")
    # shut and parked are the usual: the line over the car says so, the button does not light up for it
    car = car.replace("active=(locked), active_class=s_ok", "active=false", 1)
    car = car.replace("mt-1 {{ state_color(status) }}", "mt-1 {{ 'hs-parked' if state_label(status) == t('state_parked') else state_color(status) }}", 1)
    hero.write_text(car)


def overview_charge():
    """Overview: the last-charge card also shows the earlier charges and the month."""
    page = WEB / "templates" / "overview.html"
    main = WEB / "main.py"
    html, source = page.read_text(), main.read_text()
    mark, mount = "    {# V2L (vehicle-to-load)", "templates = Jinja2Templates("
    if mark not in html or mount not in source:
        return
    (WEB / "theme_overview.py").write_text((THEME / "theme_overview.py").read_text())
    for part, ours in (("theme_overview", "overview_charge"), ("theme_overview_basic", "overview_charge_basic")):
        (WEB / "templates" / "partials" / f"{part}.html").write_text((THEME / f"{ours}.html").read_text())
    if "theme_last_charge" not in html and "theme_charges_card" not in html:
        page.write_text(html.replace(mark, "    {{ theme_last_charge() }}\n" + mark, 1))
    # the Vehicle page's view from above (tyres, doors, windows), under the car
    html = page.read_text()
    if 'id="ov-car"' not in html and "  <!-- Last charge -->" in html:
        section = ('  <section id="ov-car" hx-get="api/vehicle-status" hx-trigger="load, every 30s" '
                   'hx-swap="innerHTML"></section>\n\n')
        page.write_text(html.replace("  <!-- Last charge -->", section + "  <!-- Last charge -->", 1))
    if "theme_overview.install" not in source:
        lines = source.split("\n")
        at = next(i for i, line in enumerate(lines) if line.startswith(mount))
        lines.insert(at + 1, "import theme_overview; theme_overview.install(templates)")
        main.write_text("\n".join(lines))


# one charge's place and its power against the battery level, for the opened row
CHARGE_JSON = '''@app.get("/charges/{charge_id}/detail.json")
async def charge_detail_json(charge_id: int):
    charge = db_reader.get_charge(charge_id)
    curve = db_reader.get_charge_power_curve(charge_id)
    return {"lat": charge.get("latitude"), "lon": charge.get("longitude"),
            "curve": [[s, p] for s, p in zip(curve.get("soc") or [], curve.get("power") or []) if s is not None and p]}


'''


CHARGE_PAGE = '''@app.get("/charges/{charge_id}", response_class=HTMLResponse)
async def charge_page(request: Request, charge_id: int, back: str = ""):
    every = db_reader._localized_charges(db_reader.get_charges(limit=1_000_000))
    order = sorted(every, key=lambda c: c.get("started_at") or "")
    # a piece of a merged charge opens the whole one
    charge_id = db_reader.get_charge(charge_id).get("merged_into_id") or charge_id
    at = next((i for i, c in enumerate(order) if c["id"] == charge_id), None)
    if at is None:
        return RedirectResponse(request.headers.get("x-ingress-path", "") + "/charges")
    charge = order[at]
    db_reader.charge_places([charge])
    day = db_reader._local_dt(charge.get("started_at"))
    return templates.TemplateResponse(request, "theme_charge.html", _ctx(
        page="charges", charge=charge, facts=_charge_facts(db_reader.get_charge_power_curve(charge_id)),
        day=i18n.fmt_day_month_year(db_reader.get_language(), day) if day else "",
        prev_id=order[at - 1]["id"] if at else None, next_id=order[at + 1]["id"] if at + 1 < len(order) else None,
        charge_types=db_reader.charge_types_localised(), fmt_dur=_fmt_dur, currency=db_reader.get_currency(),
        back_link=_back_link(back) if "_back_link" in globals() else None,
        calendar_context=False, charging_places=db_reader.charging_places_context().get("charging_places") or []))


'''


SESSIONS = "{{ t('session_inline_one') if %s.count == 1 else t('session_inline_many') }}"
CHARGES = "{{ ('carga' if @.count == 1 else 'cargas') if t('charges_title') == 'Cargas' else ('charge' if @.count == 1 else 'charges') }}"


def charges_page():
    """Charges: one summary panel instead of two rings and six tiles; small fixes to the rows."""
    main = WEB / "main.py"
    source, needle = main.read_text(), '@app.get("/charges/{charge_id}/curve.svg")'
    if needle in source and "/detail.json" not in source:
        main.write_text(source.replace(needle, CHARGE_JSON + needle))
    source = main.read_text()
    if needle in source and CHARGE_PAGE not in source:
        # an earlier version of this route goes first
        head, was, rest = source.partition(CHARGE_PAGE.split("\n", 1)[0])
        source = head + needle + rest.split(needle, 1)[1] if was else source
        main.write_text(source.replace(needle, CHARGE_PAGE + needle))
    # the charge page's map: MapLibre, the same one Mi Tesla draws with
    shutil.copytree(THEME / "maplibre", WEB / "static" / "vendor" / "maplibre", dirs_exist_ok=True)
    (WEB / "templates" / "theme_charge.html").write_text((THEME / "charge_page.html").read_text())
    templates = WEB / "templates"
    page = templates / "charges.html"
    if not page.exists():
        return
    (templates / "partials" / "theme_charges.html").write_text((THEME / "charges_summary.html").read_text())
    html = page.read_text()
    # adding and importing: two rows and the shared dialog, while Mate's forms send just what ours do
    start, end = "<!-- Add a past charge by hand", "<!-- AC vs DC distribution"
    if start in html and end in html:
        head, rest = html.split(start, 1)
        old, rest = rest.split(end, 1)
        if (set(re.findall(r' name="(\w+)"', old)) == {"date", "time", "energy", "cost", "charge_type", "odometer", "file"}
                and all(r in source for r in ('@app.post("/api/charges/manual"', '@app.post("/api/charges/import"', '@app.get("/api/charges/import-template.csv"'))):
            html = head + "{% include 'partials/theme_charge_add.html' %}\n\n" + end + rest
    # what the page has to say under its title, in one line each
    start, end = "{% if unconfirmed %}\n", "<!-- Charging status + battery + limit panel -->"
    if start in html and end in html and CHARGE_PAGE in main.read_text():
        head, rest = html.split(start, 1)
        old, rest = rest.split(end, 1)
        if all(n in old for n in ("unconfirmed_id", "{% if station %}", "station_info", "charges_station_clear")) and old.count("{% if ") == old.count("{% endif %}") - 1:
            html = head + "{% include 'partials/theme_charge_notes.html' %}\n\n" + end + rest
    for ours, name in (("charge_add", "theme_charge_add"), ("charge_notes", "theme_charge_notes"), ("dialog", "theme_dialog")):   # a restart renews ours
        if name in html or name == "theme_dialog" and "theme_charge_add" in html:
            (templates / "partials" / f"{name}.html").write_text((THEME / f"{ours}.html").read_text())
    start, end = "<!-- AC vs DC distribution", "{% if total %}\n<!-- Search + advanced filters"
    if start in html and end in html:
        head, rest = html.split(start, 1)
        html = head + "{% include 'partials/theme_charges.html' %}\n\n" + end + rest.split(end, 1)[1]
    source, was = main.read_text(), '"charges.html", _ctx(\n        page="charges", vehicle=vehicle,\n'
    if was in source and was + '        charge_limit=' not in source:   # the limit the car last reported, as the Overview reads it
        main.write_text(source.replace(was, was + '        charge_limit=db_reader.configured_charge_limit((vehicle or {}).get("vin") or ""),\n', 1))
    # "Now": one block in place of four cards; its parts go over the partials Mate polls
    (templates / "partials" / "theme_charge_limit.html").write_text((THEME / "charge_limit.html").read_text())
    start, end = "<!-- Charging status + battery + limit panel -->", "<script>\n// Fetch current charge limit on page load"
    routes = ('@app.get("/api/charging-live"', '@app.get("/api/battery-card"', '@app.get("/api/charging-chart"', "session=db_reader.open_charge()")
    if start in html and end in html and all(r in main.read_text() for r in routes) and "theme_overview.install" in main.read_text():
        head, rest = html.split(start, 1)
        html = head + "{% include 'partials/theme_charge_now.html' %}\n\n" + end + rest.split(end, 1)[1]
        for name, ours in {"theme_charge_now": "charge_now", "battery_card": "charge_now_battery", "charging_live": "charge_now_state", "charging_chart": "charge_now_chart"}.items():
            (templates / "partials" / f"{name}.html").write_text((THEME / f"{ours}.html").read_text())
    page.write_text(html)
    swaps = {
        "partials/charge_card.html": [("kW peak", "{{ t('kw_peak') }}"),
                                      # typed by hand with no end and no battery: nothing said of what is not known
                                      ("→ {{ c.ended_at|end_time(c.started_at) if c.ended_at else '' }}", "{% if c.ended_at and c.ended_at != c.started_at %}→ {{ c.ended_at|end_time(c.started_at) }}{% endif %}"),
                                      ("{{ fmt_dur(c.duration_min) }}\n      {% if c.max_power_kw %}· {{ c.max_power_kw|dec(1) }} {{ t('kw_peak') }}{% endif %}\n      · <span", "{% if c.duration_min %}{{ fmt_dur(c.duration_min) }} ·{% endif %}\n      {% if c.max_power_kw %}{{ c.max_power_kw|dec(1) }} {{ t('kw_peak') }} ·{% endif %}\n      <span"),
                                      ("""data-tip="{{ t('soc_unknown_hint') }}" tabindex="0">—</div>""", "data-no-soc></div>"),
                                      ('<span style="color:{% if is_dc %}var(--orange){% else %}var(--sky){% endif %};font-weight:700">', '<span class="ac-dc">'),
                                      ("🔗 {{ c.merged_count }}</span>", "{{ c.merged_count }} {{ t('charge_merge_segments') }}</span>"),
                                      ("{{ soc_start|dec(1) }}% → {{ soc_end|dec(1) }}% {{ soc.change(soc_start, soc_end) }}", "{{ soc_start|dec(1) }} → {{ soc_end|dec(1) }} %")],
        # the name of a place and its address part at the dot, not inside either
        "partials/charge_location.html": [
            ("{% elif charge.place and not charge.charging_place_name %}", "{% elif charge.place or charge.charging_place_name %}"),   # the line that named it is not in the row
            ("{{ place_name(charge.place, charge.place_charging) }}", "{{ charge.charging_place_name or charge.place }}"),
            ('data-address-osm{% endif %}>· {{ charge.address }}</span>', 'data-address-osm{% endif %}>· <span class="cl-addr">{{ charge.address }}</span></span>')],
        # a day's figures, as the month's: no second total, no 0,00 € for what has no price
        "partials/_charges_day_totals.html": [(SESSIONS % "day_totals", CHARGES.replace("@", "day_totals")),
            ("{{ day_totals.kwh | nice }} kWh {{ t('cal_kwh_delivered') }}", "{{ (day_totals.kwh + 0.001) | dec(1) }} kWh"),
            ("{% if day_totals.battery_kwh and day_totals.battery_kwh != day_totals.kwh %}", "{% if false %}"),
            ("{% if day_totals.has_cost %}", "{% if day_totals.has_cost and day_totals.cost %}")],
        "partials/charges_search_results.html": [(SESSIONS % "search_total", CHARGES.replace("@", "search_total")),
                                                 ("{% if search_total.battery_kwh and search_total.battery_kwh != search_total.kwh %}", "{% if false %}"),
                                                 ("{{ search_total.kwh | nice }} kWh {{ t('cal_kwh_delivered') }}", "{{ (search_total.kwh + 0.001) | dec(1) }} kWh"),
                                                 ("{% if search_total.has_cost %}", "{% if search_total.has_cost and search_total.cost %}")],
        "partials/charge_type_badge.html": [('style="background:#f59e0b22;color:var(--amber);', 'class="ct-unknown" style="background:#f59e0b22;color:var(--amber);'),
                                            ('<button type="submit" title="{{ t(\'charge_free_hint\') }}"', '<button type="submit" aria-pressed="{{ \'true\' if charge.is_free else \'false\' }}" title="{{ t(\'charge_free_hint\') }}"')],
        "partials/charges_calendar_month.html": [("{% if total.battery_kwh and total.battery_kwh != total.kwh %}", "{% if false %}"), ("{% if total.has_cost %}", "{% if total.has_cost and total.cost %}"),
            ('title="{{ t(\'charges_calendar_prev\') }}"\n', 'title="{{ t(\'charges_calendar_prev\') }}" aria-label="{{ t(\'charges_calendar_prev\') }}"\n'), ('title="{{ t(\'charges_calendar_next\') }}"\n', 'title="{{ t(\'charges_calendar_next\') }}" aria-label="{{ t(\'charges_calendar_next\') }}"\n'),
            ("{{ cell.kwh|nice }}</span>", "{{ cell.kwh | dec(1) }} kWh</span>"), ("{{ cell.kwh | nice }}</span>", "{{ cell.kwh | dec(1) }} kWh</span>"), ("{{ cell.count }}⚡</span>", "×{{ cell.count }}</span>"),
            # the month's figures, each under its name, as the trips calendar heads them
            ('<span class="text-slate-400">{{ total.count }} ', '<span data-tip="{{ \'Cargas\' if t(\'charges_title\') == \'Cargas\' else \'Charges\' }}">{{ total.count }}</span><span class="hidden">'),
            ('<span class="text-yellow-400 font-semibold" title="{{ t(\'cal_kwh_delivered_help\') }}">{{ total.kwh | nice }} kWh {{ t(\'cal_kwh_delivered\') }}</span>', '<span data-tip="{{ \'Energía\' if t(\'charges_title\') == \'Cargas\' else \'Energy\' }}">{{ (total.kwh + 0.001) | dec(1) }} kWh</span>'),
            ('<span class="text-green-400 font-semibold">{{ total.cost | money }}</span>', '<span data-tip="{{ \'Coste\' if t(\'charges_title\') == \'Cargas\' else \'Cost\' }}">{{ total.cost | money }}</span>')],
    }
    for name, pairs in swaps.items():
        part = templates / name
        if not part.exists():
            continue
        text = part.read_text()
        for old, new in pairs:
            if new not in text:
                text = text.replace(old, new)
        part.write_text(text)


def swap(name, pairs):
    """Replaces text in one of Mate's files; what is not there (another version, or done already) stays."""
    path = WEB / name
    if not path.exists():
        return
    text = path.read_text()
    for old, new in pairs:
        if not new or new not in text:
            text = text.replace(old, new)
    path.write_text(text)


ES = "t('charges_title') == 'Cargas'"
SAVED_LIMIT = """db_reader.set_setting("charge_limit_percent_" + ((db_reader.get_vehicle()[0] or {}).get("vin") or "").lower(), str(%s))"""


def honest():
    """Figures and states Mate gives as certain when they are not: an unread schedule shown as "off", a cost of
    zero with no prices, a battery health taken from one charge, visits counted twice."""
    swap("templates/partials/trip_row.html", [      # the same consumption as the trip's own page
        ("{% set split = trip_energy_split(trip) if not is_reev else none %}", "{% set split = none %}")])
    whole = ('    <span class="stat-value text-emerald-400">{{ cost100_val(c100.total_100km) | money }}</span>\n'
             '    <span class="text-slate-400 text-sm">/{{ dist100_unit() }}</span>')
    few = ("{% if c100.partial or c100.elec_missing %}<span class=\"text-sm\">{% if " + ES + " %}Solo {{ c100.priced_charges or 0 }} de {{ c100.total_charges }} cargas con precio."
           "{% else %}Only {{ c100.priced_charges or 0 }} of {{ c100.total_charges }} charges priced.{% endif %} <a class=\"st-rate\" href=\"costs\">{{ 'Pon tu tarifa' if " + ES + " else 'Set your rate' }}</a></span>{% else %}\n")
    swap("templates/partials/statistics/_cost100.html", [
        (whole, few + whole + "{% endif %}"), ("{% if c100.partial %}\n    ·", "{% if false %}\n    ·"), ("{% if c100.elec_missing %}\n    ·", "{% if false %}\n    ·")])
    for name in ("_tiles", "_tiles_more", "_regen", "_months"):
        path = WEB / "templates" / "partials" / "statistics" / f"{name}.html"
        if path.exists():
            path.write_text(re.sub(r"\|\s*nice(?=\s*\}\})", "| dec(1)", path.read_text()))
    swap("db_reader.py", [
        ('    c["total_kwh_charged"] = round(sum(_billed_kwh(g) for g in groups), 2) if groups else None\n    total_kwh',
         '    c["total_kwh_charged"] = round(sum(_billed_kwh(g) for g in groups), 2) if groups else None\n    c["charge_count"] = len(groups)\n    total_kwh'),
        ('for lat, lon in ((r["start_lat"], r["start_lon"]), (r["end_lat"], r["end_lon"])):', 'for lat, lon in ((r["end_lat"], r["end_lon"]),):')])
    # Mate's best only looks at trips of 15 km or more: it can come out worse than the average
    swap("templates/partials/statistics/_tiles.html", [("{% if totals.best_efficiency %}", "{% if totals.best_efficiency and totals.best_efficiency <= (totals.avg_efficiency or 999) %}")])
    # battery health: a percentage only once three charges back it
    path = WEB / "templates" / "partials" / "battery_health.html"
    if path.exists():
        text = path.read_text()
        start, end = "  {{ tile(t('battery_soh'), soh,", "  {{ tile(t('battery_nominal'), health.nominal_kwh,"
        if start in text and end in text and "theme-few" not in text:
            head, rest = text.split(start, 1)
            text = (head + "{% set few = health.sample_count < 3 %}\n"
                    "  {{ tile(t('battery_soh'), '—' if few else [soh, 100]|min|round|int, '' if few else '%') }}\n"
                    "  {{ tile(t('battery_est_capacity'), health.latest_capacity_kwh|dec(1), 'kWh') }}\n"
                    + end.replace("nominal_kwh", "nominal_kwh|dec(1)") + rest.split(end, 1)[1])
            text = text.replace("<!-- Trend chart -->", "{% if health.sample_count < 3 %}<p class=\"theme-few\">{% if " + ES + " %}Orientativo: {{ 'solo una carga válida' if health.sample_count == 1 else 'solo dos cargas válidas' }}. "
                                "La salud sale a partir de tres.{% else %}A rough figure: {{ health.sample_count }} valid charge(s) so far. Health shows from three.{% endif %}</p>{% endif %}\n<!-- Trend chart -->", 1)
            path.write_text(text)
    swap("locales/es.json", [
        ('"best_efficiency": "Mejor consumo"', '"best_efficiency": "Mejor trayecto (15 km o más)"'),
        (" Las cargas que terminan cerca del 100 % son las que más pesan, porque es cuando el BMS recalibra el estado de carga.", ""),
        (" — el ± del globo indica cuánto", ""), ("la cifra principal es la media de las cargas más recientes", "la cifra principal junta las cargas más recientes"),
        ('"events_kind_ready": "READY"', '"events_kind_ready": "Coche encendido o apagado"'),
        ('"events_ready_on": "READY encendido"', '"events_ready_on": "Coche encendido"'), ('"events_ready_off": "READY apagado"', '"events_ready_off": "Coche apagado"')])
    # schedules: "could not be read" is not "there is none", and only what was read can be saved
    limit = 'db_reader.set_setting("charge_limit_percent", str(percent))'
    window = "db_reader.set_charge_schedule_window(enabled, start, end)"
    swap("main.py", [
        ("    return sched or {}\n", '    return {"unread": True} if sched is None else sched\n'),
        ("    return (sched or [{}])[0] if sched else {}\n", '    return {"unread": True} if sched is None else ({**sched[0], "count": len(sched), "every": sched} if sched else {})\n'),
        ("        " + limit + "\n", "        " + limit + "\n        " + SAVED_LIMIT % "percent" + "\n"),
        ("        " + window + "\n", "        " + window + "\n        " + SAVED_LIMIT % "soc" + "\n")])
    for name, pre in (("charge_schedule", "cs"), ("climate_schedule", "cls")):
        first = "      var on = !!(d &&" if pre == "cs" else "      var has = !!(d &&"
        swap(f"templates/partials/{name}.html", [
            ("then(function (d) {\n" + first, f"then(function (d) {{\n      if (thUnread('{pre}', d)) return;\n" + first),
            ("}).catch(function () {});", f"}}).catch(function () {{ thUnread('{pre}', {{ unread: true }}); }});"),
            ("}).catch(function () { syncTemp(); });", f"}}).catch(function () {{ syncTemp(); thUnread('{pre}', {{ unread: true }}); }});"),
            ("(on && d && d.cycles)", "(d && d.cycles)"), ("if (on && Array.isArray(d.days))", "if (Array.isArray(d.days))"),
            (f"    if (!on) for (var i = 0; i < 7; i++) {{ var b = document.getElementById('{pre}-day-' + i); if (b) b.checked = false; }}\n", ""),
            ('step="5" value="80"', 'step="1" value="{{ theme_limit() or 80 }}"')])
    # navigation: what is sent is what is written
    swap("templates/navigation.html", [
        ("    const a = document.getElementById('nav-address').value.trim();\n", "    navForget();\n    const a = document.getElementById('nav-address').value.trim();\n"),
        ("if (!r.ok) { res.textContent = '⚠️ {{ t(\"nav_not_found\") }}'; return; }", "if (!r.ok) { res.textContent = r.status === 404 ? '{{ t(\"nav_not_found\") }}' : navWrong; return; }"),
        ("    } catch (e) {\n      res.textContent = '⚠️ {{ t(\"nav_not_found\") }}';", "    } catch (e) {\n      res.textContent = navWrong;"),
        ("    chargerMarkers = [];\n    try {", "    chargerMarkers = [];\n    navChargerList([]);\n    try {"),
        ("    if (!navDest) return;\n", "    const go = document.getElementById('nav-send-btn');\n    if (!navDest || go.disabled) return;\n    go.disabled = true;\n"),
        ("      st.innerHTML = '<span style=\"color:#ef4444\">✗</span>';\n    }\n",
         "      st.textContent = {{ ('No se ha podido enviar. Comprueba la conexión e inténtalo otra vez.' if " + ES + " else 'It could not be sent. Check the connection and try again.')|tojson }};\n    }\n    go.disabled = !navDest;\n"),
        ("  async function navSearch() {", "  const navWrong = {{ ('La búsqueda no funciona ahora. Inténtalo dentro de un momento.' if " + ES + " else 'The search is not working right now. Try again in a moment.')|tojson }};\n"
         "  function navForget() {\n    navDest = null;\n    if (navDestMarker) { navMap.removeLayer(navDestMarker); navDestMarker = null; }\n    document.getElementById('nav-send-btn').disabled = true;\n"
         "    document.getElementById('nav-result').textContent = document.getElementById('nav-status').textContent = '';\n  }\n"
         "  ['nav-address', 'nav-city'].forEach(function (id) { document.getElementById(id).addEventListener('input', navForget); });\n\n  async function navSearch() {")])
    # the rule that hides commands goes inside the part that is refreshed: outside it, it stayed for good
    grid = WEB / "templates" / "partials" / "cmd_grid.html"
    rule = "{% if api_v2_command_css %}<style>{{ api_v2_command_css|safe }}</style>{% endif %}"
    if grid.exists():
        text = grid.read_text()
        if text.count(rule) == 1 and text.index(rule) < text.find('<div id="cmd-grid"'):
            text = text.replace(rule, "", 1)
            at = text.index(">", text.index('<div id="cmd-grid"')) + 1
            grid.write_text(text[:at] + rule + text[at:])
    swap("templates/settings.html", [("<span>10s</span><span>5 min</span>", "<span>10 s</span><span>10 min</span>")])
    swap("templates/partials/status_card.html", [("{% if battery_price is not none %}", "{% if battery_price %}")])
    swap("templates/partials/overview_hero.html", [
        ('    <button hx-post="api/command/{{ cmd }}" hx-target="#hero-cmd-result"', '    <button aria-label="{{ label }}" hx-post="api/command/{{ cmd }}" hx-target="#hero-cmd-result"')])
    swap("static/band-chart.js", [      # no empty axis kept on the right
        ("{ seriesName: '_right', opposite: true,", "{ seriesName: '_right', opposite: true, show: bands.some(function (b) { return b.right; }),"),
        ("- 66 - 2 * col", "- 66 - (bands.some(function (b) { return b.right; }) ? 2 : 1) * col"),
        ("fontSize: '10px'", "fontSize: '12px'"), ("pen.font = '10px '", "pen.font = '12px '")])
    # the legend under the chart already gives these two times
    swap("templates/partials/statistics/_chart.html", [
        ("{%- if chart.asleep_min >= 1 %}", "{%- if false %}"), ("{%- if chart.silent_min >= 1 %}", "{%- if false and true %}")])


def mate_theme():
    """Mate's own theme and menu (since 5.16): open as the device does until told otherwise, keep what was chosen
    with this theme's earlier buttons, and take our maps for what they are: nothing to load again."""
    swap("templates/partials/_palette.html", [
        ("return localStorage.getItem(KEY); }", "return localStorage.getItem(KEY) || localStorage.getItem('theme-mode') || 'auto'; }"),
        ("catch (e) { return null; } }\n      function choice()", "catch (e) { return 'auto'; } }\n      function choice()"),
        ("localStorage.getItem('lm_menu_folded') === '1'", "(localStorage.getItem('lm_menu_folded') ?? localStorage.getItem('side-min')) === '1'"),
        ("!c.closest('.leaflet-container')", "!c.closest('.leaflet-container, .maplibregl-map')")])


def tailwind_in_turn():
    """Tailwind builds its rules in the browser and marks a class as done before its rule exists. When the page changes
    while a build is starting, the next one takes its list away and those classes never get a rule: in Safari the page
    came out with no layout at all. Here each build waits for the one before. Not finding the place is an error."""
    path = WEB / "static" / "vendor" / "tailwind.js"
    text, old = path.read_text(), "async function pf(r=!1){"
    if "function pfOne(" not in text:
        if text.count(old) != 1:
            raise RuntimeError("tailwind.js: the function that builds the styles is not where it was")
        path.write_text(text.replace(old, "var pfLast=Promise.resolve();function pf(r=!1){var one=()=>pfOne(r);return pfLast=pfLast.then(one,one)}async function pfOne(r=!1){"))
    for page in (WEB / "templates").rglob("*.html"):      # a new address, or the phone keeps the copy it has
        html = page.read_text()
        if 'vendor/tailwind.js"' in html:
            page.write_text(html.replace('vendor/tailwind.js"', 'vendor/tailwind.js?v=turn"'))


def apply():
    tailwind_in_turn()
    css = (THEME / "theme.css").read_text() + (THEME / "chrome.css").read_text() + icon_css() + glyph_css()
    spec = importlib.util.spec_from_file_location("light", THEME / "light.py")
    light = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(light)
    css += light.derive(css) + (THEME / "light.css").read_text()
    js = (THEME / "theme.js").read_text()
    mate_theme()
    events_in_pages()
    events_log()
    map_page()
    category_icons()
    vehicle_page()
    car_state()
    day_view()
    release_cable()
    curve_legend()
    chart_height()
    overview_charge()
    overview_car()
    costs_page()
    report_page()
    service_plan()
    vehicle_title()
    charges_page()
    honest()
    stats_pages()
    overview_page()
    wallbox_page()
    prep_pages()
    settings_page()
    navigation_page()
    trip_page()
    trip_joins()
    trips_apart()
    battery_page()
    (WEB / "static" / "theme.css").write_text(css)
    (WEB / "static" / "theme.js").write_text(js)
    version = hashlib.sha256((css + js).encode()).hexdigest()[:10]
    tags = (f'<link rel="stylesheet" href="static/theme.css?v={version}">\n'
            f'<script src="static/theme.js?v={version}"></script>\n')

    # the pack size turns the battery used into kWh, the way Mate does for a finished trip
    main = WEB / "main.py"
    source = main.read_text()
    needle = "return dict(trip, soc_now=socs[-1] if socs else None, distance_km=km, "
    if needle in source and needle + "capacity_kwh" not in source:
        main.write_text(source.replace(needle, needle + "capacity_kwh=db_reader.get_battery_capacity_kwh(), "))

    # the route's coordinates, for the map behind each thumbnail
    source = main.read_text()
    needle = '@app.get("/trips/{trip_id}/route.svg")'
    if needle in source and "/route.json" not in source:
        main.write_text(source.replace(needle, ROUTE_JSON + needle))

    # the Trips search answers in pages: the list loads more as it is scrolled
    source = main.read_text()
    head = re.compile(r'(async def trips_search\(request: Request.*?year: int = 0, month: int = 0)\):', re.S)
    answer = 'return templates.TemplateResponse(request, "partials/trips_search_results.html", ctx)'
    if head.search(source) and answer in source and "X-More" not in source:
        source = head.sub(r"\1, offset: int = 0, limit: int = 0):", source, count=1)
        main.write_text(source.replace(answer, PAGE_OF_RESULTS))

    injected = 0
    files = list((WEB / "templates").rglob("*.html")) + list((WEB / "static").glob("*.js"))
    for path in files:
        if path.name == "theme.js":
            continue
        text = path.read_text()
        new = HEX.sub(lambda m: "#" + COLORS[m.group(1).lower()], text)
        new = RGB.sub(rgb, new)
        if path.name == "trip_live_chart.html":
            # what theme.js needs to total up the trip in progress
            new = new.replace('<div class="card p-0 overflow-hidden mb-6">', LIVE_CARD)
        # maps and charts drawn the calm way: blue route, round ends, thin lines, no boxes behind them
        if path.name == "trip-track.js":
            new = new.replace("{ color: '#ffffff', weight: 8, opacity: 0.7 }", "{ color: '#ffffff', weight: 7, opacity: 0.12 }")
            new = new.replace("{ color: '#e63946', weight: 5, opacity: 1.0 }", "{ color: '#4f7df0', weight: 4, opacity: 1.0 }")
        if path.name in ("trip_profile_chart.html", "band-chart.js"):
            for old, soft in CHART_COLORS.items():
                new = new.replace(old, soft)
            new = new.replace("\u25a0", "\u25cf").replace("\u25a1", "\u25cb")
        if path.name == "band-chart.js":
            new = new.replace("colors.push(c.color); widths.push(2);", "colors.push(c.color); widths.push(1.5);")
            new = re.sub(r"r < b\.gap \? 'transparent' : '#[0-9a-fA-F]{6}'", "'transparent'", new)
        if path.name == "trips_calendar_month.html" and "data-kwh" not in new:
            # each day already has its energy, the cell just does not carry it
            new = new.replace('data-day="{{ cell.day }}"', 'data-day="{{ cell.day }}"{% if cell.kwh_used and not is_reev %} data-kwh="{{ cell.kwh_used | nice }}"{% endif %}', 1)
        # energy with one decimal in summaries, lists and calendar, as everywhere else
        if path.name in ("trips.html", "trips_search_results.html", "trips_calendar_month.html", "_trips_day_totals.html", "charges_calendar_month.html", "charges_search_results.html", "trip_row.html", "theme_recent.html") and 'filters["dec"]' in main.read_text():
            new = re.sub(r"([\w.]+)\s*\|\s*nice(\s*\}\}(?:<span class=\"u\">| )kWh(?!/))", r"\1 | dec(1)\2", new)
            new = new.replace('data-kwh="{{ cell.kwh_used | nice }}"', 'data-kwh="{{ cell.kwh_used | dec(1) }}"').replace("{{ total.battery_kwh | nice }}", "{{ total.battery_kwh | dec(1) }}").replace("{{ search_total.battery_kwh | nice }}", "{{ search_total.battery_kwh | dec(1) }}")
        if path.suffix == ".html":
            # Statistics tabs become a segmented control
            new = new.replace("inline-flex flex-wrap rounded-lg border border-slate-600 overflow-hidden mt-3", "seg flex-wrap mt-3")
            new = new.replace("{% if tab == key %}bg-brand/20 text-white{%", "{% if tab == key %}seg-on{%")
        # a restarted container still carries the previous tags: refresh their version
        new = re.sub(r"(static/theme\.(?:css|js)\?v=)\w+", lambda m: m.group(1) + version, new)
        if path.suffix == ".html" and "</head>" in new and "static/theme.css" not in new:
            new = new.replace("</head>", tags + "</head>", 1)
            injected += 1
        if new != text:
            path.write_text(new)
    print(f"[theme] applied, {injected} page heads patched", flush=True)


if __name__ == "__main__":
    # Mate's own code as it was before this start: what goes back if a change leaves it unreadable
    before = {p: p.read_text() for p in WEB.glob("*.py")}
    try:
        apply()
    except Exception as exc:  # a broken theme must never stop Mate from recording
        print(f"[theme] not applied, starting with the stock look: {exc!r}", flush=True)
    for path, text in before.items():
        try:
            compile(path.read_text(), str(path), "exec")
        except SyntaxError as exc:
            print(f"[theme] {path.name} left as it was: {exc}", flush=True)
            path.write_text(text)
    os.execv("/run.sh", ["/run.sh"])
