"""Theme: which trips of a day can be joined, asked of Mate's own rule (stop under 90 min, no charge in between)."""
import logging

import db_reader as db_r


def joins(trips):
    """{trip id: {b_id, gap_min}} for each trip of the list that can be joined to the one driven after it."""
    try:
        ids = {trip["id"] for trip in trips}
        if not ids:
            return {}
        return {p["a_id"]: p for p in db_r.get_mergeable_pairs(db_r.TRIP_MERGE_GAP_MAX) if p["a_id"] in ids}
    except Exception:  # noqa: BLE001 - without it the day still shows its trips
        logging.getLogger("theme").exception("trips that can be joined")
        return {}


def install(templates):
    templates.env.globals["theme_joins"] = joins
