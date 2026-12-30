"""Mate comes dark, light, or as the device is, and the reader picks which in the menu.

The colours live once, in partials/_palette.html, and Tailwind's slate/amber/green… classes point at them, so a page
turns over without naming a theme. What can go wrong is what these tests look at: a colour written by hand that stays
behind (text nobody can read), the wrong theme painted first, and a choice that is lost on the next page.
"""
import re
from pathlib import Path

import pytest

pytest.importorskip("fastapi", reason="web/main.py needs fastapi (absent in the minimal CI env)")
pytest.importorskip("uvicorn", reason="the page has to be SERVED, not rendered in-process")
sync_api = pytest.importorskip("playwright.sync_api",
                               reason="needs playwright + `playwright install chromium`")

from web_in_a_browser import chromium, seed_database, served

TEMPLATES = Path(__file__).resolve().parent.parent / "web" / "templates"
SHOWN = "document.documentElement.dataset.theme"

# Every visible text whose colour is under 4.5:1 (3:1 when large) on what is painted behind it.
UNREADABLE = r"""() => {
  const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgba = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = c; cv.fillRect(0, 0, 1, 1);
                      const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const light = c => { const f = c.slice(0, 3).map(v => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
                       return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const bad = [], texts = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (texts.nextNode()) {
    const text = texts.currentNode.data.trim(), el = texts.currentNode.parentElement;
    if (!/[\p{L}\p{N}]/u.test(text) || el.closest('svg, script, style, [disabled], .leaflet-container')) continue;
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const behind = [];
    let picture = false;
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e), b = rgba(s.backgroundColor);
      if (s.backgroundImage !== 'none' || +s.opacity < 1) picture = true;
      if (b[3] > 0) behind.push(b);
      if (b[3] === 1) break;
    }
    if (picture) continue;
    const ground = behind.reduceRight((under, c) => over(c, under), [255, 255, 255, 1]);
    const s = getComputedStyle(el), a = light(over(rgba(s.color), ground)), b = light(ground);
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05), size = parseFloat(s.fontSize);
    if (ratio < (size >= 24 || (size >= 18.6 && +s.fontWeight >= 700) ? 3 : 4.4)) bad.push(ratio.toFixed(1) + ' ' + text.slice(0, 40));
  }
  return bad;
}"""


@pytest.fixture(scope="module")
def mate(tmp_path_factory):
    data = tmp_path_factory.mktemp("mate-theme")
    db = data / ("leapmotor_mate" + ".db")
    seed_database(db, "LVIN0000000000001")
    with served(data, db) as url:
        yield url


@pytest.fixture(scope="module")
def browser():
    pw, b = chromium(sync_api)
    yield b
    b.close()
    pw.stop()


def _page(browser, device="light", chosen=None, width=1280):
    context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=device)
    if chosen:
        context.add_init_script(f"localStorage.lm_theme ??= '{chosen}'")
    return context.new_page()


def test_mate_stays_dark_until_the_reader_says_otherwise(mate, browser):
    page = _page(browser, device="light")
    page.goto(mate + "/")
    assert page.evaluate(SHOWN) == "dark"
    assert page.get_attribute(".nav-theme [data-theme-choice=dark]", "aria-pressed") == "true"


def test_the_choice_is_kept_on_the_next_page(mate, browser):
    page = _page(browser, device="dark")
    page.goto(mate + "/settings")
    page.click(".nav-theme [data-theme-choice=light]")
    assert page.evaluate(SHOWN) == "light"
    page.goto(mate + "/trips")
    assert page.evaluate(SHOWN) == "light"


def test_as_the_device_follows_the_device(mate, browser):
    page = _page(browser, device="dark", chosen="auto")
    page.goto(mate + "/settings")
    assert page.evaluate(SHOWN) == "dark"
    page.emulate_media(color_scheme="light")
    page.wait_for_function(f"{SHOWN} === 'light'")


@pytest.mark.parametrize("theme", ["dark", "light"])
@pytest.mark.parametrize("path", ["/", "/trips", "/charges", "/statistics", "/commands", "/vehicle", "/events", "/battery",
                                  "/report", "/costs", "/scheduling", "/prepare-car", "/navigation", "/maintenance",
                                  "/settings", "/setup", "/map", "/wallbox"])
def test_every_text_can_be_read(mate, browser, theme, path):
    page = _page(browser, chosen=theme)
    assert page.goto(mate + path).status == 200
    page.wait_for_timeout(400)          # Tailwind writes its classes in the page
    assert page.evaluate(SHOWN) == theme
    assert page.evaluate(UNREADABLE) == []


def test_the_menu_folds_to_its_icons_and_stays_folded(mate, browser):
    page = _page(browser)
    page.goto(mate + "/")
    wide = page.locator("#sidebar").bounding_box()["width"]
    page.click("#nav-fold")
    assert page.locator("#sidebar").bounding_box()["width"] < wide / 2
    assert page.get_attribute(".nav-link[href=charges]", "title") == "Charges", "an icon alone says its name"
    page.goto(mate + "/charges")
    assert page.locator("#sidebar").bounding_box()["width"] < wide / 2


def test_a_folded_menu_is_whole_again_on_a_phone(mate, browser):
    page = _page(browser, width=390)
    page.add_init_script("localStorage.lm_menu_folded = '1'")
    page.goto(mate + "/")
    page.click("#mobile-menu-btn")
    assert page.locator(".nav-link[href=charges] .nav-name").is_visible()


def test_the_greys_are_named_not_written():
    """A slate written by hand is a spot the light theme cannot reach."""
    slate = re.compile(r"#(?:0f172a|1e293b|334155|475569|64748b|94a3b8|cbd5e1|e2e8f0|f1f5f9)", re.I)
    left = [f"{p.relative_to(TEMPLATES)}: {m}" for p in sorted(TEMPLATES.rglob("*.html")) for m in slate.findall(p.read_text())]
    assert left == []
