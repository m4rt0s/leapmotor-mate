"""A search's Back to calendar returns to the month the calendar showed when the search was made.

Trips search from a form that carries the month, for the results' Back to calendar. The form took it
from the page as first drawn, and the calendar's arrows and year buttons change the month without drawing the page
again: a search after them went back to the month the page had opened on. The form now follows the calendar.

On Charges the list that is searched and the calendar are two views of one history: a search leaves the calendar
alone, and the switch shows it again on the month the arrows picked.
"""
import pytest
from events_fixture import Car, serve, web
from test_a_charge_opened_from_a_trip_leads_back_to_it import _trip_with_a_charge_after_it
from web_in_a_browser import COUNT_CALENDAR_SWAPS, calendar_drawn, wired

INGRESS = "/api/hassio_ingress/tok"


def _search_and_back_on_trips(page):
    page.locator("#trips-search-q").press_sequentially("nothing like it")
    wired(page.locator("#trips-calendar-month-wrap button", has_text="Back to calendar")).click()


def _search_and_back_on_charges(page):
    page.locator("[data-show=list]").click()
    page.locator("#charges-search-q").press_sequentially("nothing like it")
    page.locator("#charges-list [data-charges-clear]").wait_for()
    page.locator("[data-show=calendar]").click()
    assert page.locator("#charges-calendar-month").is_visible()


@pytest.mark.parametrize("page_name, search_and_back",
                         [("trips", _search_and_back_on_trips), ("charges", _search_and_back_on_charges)],
                         ids=["trips", "charges"])
def test_back_to_calendar_returns_to_the_month_the_arrows_picked(tmp_path, monkeypatch, page_name, search_and_back):
    car = Car(tmp_path)
    client = web(car, monkeypatch)
    _trip_with_a_charge_after_it(car)        # a page with no trips or charges yet shows no calendar
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(COUNT_CALENDAR_SWAPS)
        page.route("**/*", serve(client, INGRESS))
        page.goto(f"http://mate.test{INGRESS}/{page_name}")
        calendar_drawn(page)
        if page_name == "charges":
            page.locator("[data-show=calendar]").click()
        page.locator(f"#{page_name}-calendar-month button[hx-get]").first.click()      # the arrow to the month before
        page.wait_for_url(lambda url: "month=" in url)
        month = page.locator("[data-cal-month]").get_attribute("data-cal-month")
        search_and_back(page)
        page.wait_for_function(f"document.querySelector('[data-cal-month]')?.dataset.calMonth === {month!r}")
        assert errors == []
        browser.close()
