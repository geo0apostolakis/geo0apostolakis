"""Refresh the bundled calendar backup and two portable SVG previews.

Run from the root with: python3 -m scripts.snapshot
The web handler always tries GitHub first and labels a backup with its date.
"""
import json

from api.city import ASSETS, fetch_calendar, render


def update():
    first, counts = fetch_calendar()
    data = {"first": first.isoformat(), "counts": counts}
    (ASSETS / "activity.json").write_text(json.dumps(data) + "\n", encoding="utf-8")
    for compact, filename in ((False, "city.svg"), (True, "compact.svg")):
        (ASSETS / filename).write_text(render(first, counts, compact), encoding="utf-8")


if __name__ == "__main__":
    update()
