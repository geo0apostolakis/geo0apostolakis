"""Offline checks for the artwork, calendar and HTTP handler."""
import json
from datetime import date, timedelta
from http.server import HTTPServer
from pathlib import Path
from threading import Thread
from unittest import TestCase
from unittest.mock import patch
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from api import city
from scripts import banner, story

ROOT = Path(__file__).resolve().parents[1]
SUNDAY = date(2025, 12, 7)


def sample(counts):
    """Like GitHub, emit one row per weekday, with the values in tooltip nodes."""
    calendar = [f'<h2 id="js-contribution-activity-description">{sum(counts):,} contributions in the last year</h2>']
    for weekday in range(7):
        for i in range(weekday, len(counts), 7):
            count = counts[i]
            text = f"{count:,}" if count else "No"
            suffix = "" if count == 1 else "s"
            calendar.append(f'<td data-date="{SUNDAY + timedelta(days=i)}" id="day{i}"></td>'
                            f'<tool-tip for="day{i}">{text} contribution{suffix} on this day.</tool-tip>')
    return "\n".join(calendar)


def parse(text):
    parser = city.CalendarParser()
    parser.feed(text)
    parser.close()
    return parser.calendar()


class PublicCalendar(TestCase):
    def test_timezone_independent_day_order_and_thousand_separators(self):
        for n in (365, 366, 367, 368, 369, 370, 371):
            with self.subTest(days=n):
                counts = [0, 1000, 1, 21, 0] + [n % 21 for n in range(n - 5)]
                self.assertEqual(parse(sample(counts)), (SUNDAY, counts))

    def test_rejects_empty_partial_or_inconsistent_responses(self):
        page = sample([1] * 365)
        for text in ("", "<html>Unavailable</html>", page.replace('for="day1"', 'for="missing"'),
                     page.replace("365 contributions", "366 contributions"),
                     page.replace("2025-12-07", "2025-12-08"), sample([0] * 364)):
            with self.assertRaises(ValueError):
                parse(text)

    def test_timeout_and_markup_change_have_a_dated_fallback(self):
        for error in (TimeoutError(), ValueError(), city.HTTPException()):
            with patch.object(city, "fetch_calendar", side_effect=error):
                first, counts, fallback = city.current_calendar()
                self.assertTrue(fallback)
                graphic = ET.fromstring(city.render(first, counts, fallback=fallback))
                title = graphic.find("{*}title").text
                self.assertIn(f"{sum(counts):,} contributions through ", title)
                self.assertIn(str((first + timedelta(days=len(counts) - 1)).year), title)

    def test_each_day_appears_once_even_on_mobile(self):
        for counts in ([0] * 365, [1] * 371, [0, 1, 4, 5, 9, 10, 19, 20, 200] + [0] * 360):
            for compact in (True, False):
                svg = ET.fromstring(city.render(SUNDAY, counts, compact))
                sites = svg.findall('.//{*}use[@href="#site"]')
                homes = svg.findall('.//{*}g[@class="home"]/{*}use')
                self.assertEqual(len(sites), len(counts))
                expected = [f"#house{1 + (n >= 5) + (n >= 10) + (n >= 20)}" for n in counts if n]
                self.assertEqual([el.get("href") for el in homes], expected)

    def test_ferry_finds_open_channel_or_passes_below_a_full_city(self):
        self.assertEqual(city.channel([1] * 371), [7] * 53)
        counts = ([1, 1, 0, 1, 1, 1, 1] + [1, 1, 1, 0, 1, 1, 1]) * 26
        route = city.channel(counts)
        self.assertEqual(route, [2, 3] * 26)
        self.assertTrue(all(abs(a - b) <= 1 for a, b in zip(route, route[1:])))

    def test_endpoint_returns_svg_and_head_without_body(self):
        with patch.object(city, "fetch_calendar", return_value=(SUNDAY, [1] * 365)), \
                HTTPServer(("127.0.0.1", 0), city.handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for path, width in (("/city.svg", "900"), ("/compact.svg", "460"), ("/api/city?compact=1", "460")):
                    url = f"http://127.0.0.1:{server.server_port}{path}"
                    with urlopen(url, timeout=3) as response:
                        self.assertEqual(response.headers.get_content_type(), "image/svg+xml")
                        self.assertIn("s-maxage=3600", response.headers["Vercel-CDN-Cache-Control"])
                        body = response.read()
                        self.assertEqual(ET.fromstring(body).get("width"), width)
                    with urlopen(Request(url, method="HEAD"), timeout=3) as response:
                        self.assertEqual(int(response.headers["Content-Length"]), len(body))
                        self.assertEqual(response.read(), b"")
            finally:
                server.shutdown()
                thread.join()


class ProfileArt(TestCase):
    def test_generated_assets_are_reproducible_and_self_contained(self):
        data = json.loads((city.ASSETS / "activity.json").read_text())
        first = date.fromisoformat(data["first"])
        artwork = {
            "banner.svg": banner.render(),
            "story.svg": story.render(),
            "story-mobile.svg": story.render(True),
            "assets/city.svg": city.render(first, data["counts"]),
            "assets/compact.svg": city.render(first, data["counts"], True),
            "assets/silver.svg": (city.ASSETS / "silver.svg").read_text(),
        }
        for file, svg in artwork.items():
            with self.subTest(file=file):
                self.assertTrue((ROOT / file).read_text() == svg, f"Rebuild {file}")
                self.assertIn("prefers-reduced-motion", svg)
                self.assertNotIn("{{", svg)
                self.assertNotIn("next company", svg.lower())
                dom = ET.fromstring(svg)
                self.assertFalse(dom.findall(".//{*}script"))
                ids = {el.get("id") for el in dom.iter() if el.get("id")}
                for el in dom.iter():
                    if (ref := el.get("href")):
                        self.assertTrue(ref.startswith("data:image/") or ref[1:] in ids)

    def test_first_lines_lead_with_the_result_and_app(self):
        source = (ROOT / "README.md").read_text()
        intro = source.split("<picture>", 1)[0]
        for phrase in ("2nd place", "Commit Athens 2", "Poomly", "my own taekwondo app"):
            self.assertIn(phrase, intro)
        self.assertNotIn("next company", source.lower())
        self.assertNotIn("AI security", source)
        self.assertEqual(source.count("<details>"), source.count("</details>"))
