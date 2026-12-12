"""Draw the public contribution calendar on demand. No accounts, tokens or writes."""
import json
import re
from base64 import b64encode
from bisect import bisect_right
from datetime import date, timedelta
from html.parser import HTMLParser
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler
from math import sin
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
CALENDAR = "https://github.com/users/geo0apostolakis/contributions"
LEVELS = (1, 5, 10, 20)
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


class CalendarParser(HTMLParser):
    """Match count labels to dates by ID. The table itself is in weekday order."""

    def __init__(self):
        super().__init__()
        self.dates = {}
        self.counts = {}
        self.active_id = None
        self.total = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and attrs.get("data-date") and attrs.get("id"):
            self.dates[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        elif tag == "tool-tip":
            self.active_id = attrs.get("for")
        elif attrs.get("id") == "js-contribution-activity-description":
            self.active_id = "summary"

    def handle_endtag(self, tag):
        if tag in ("tool-tip", "h2"):
            self.active_id = None

    def handle_data(self, text):
        match = re.match(r"\s*(No|[\d,]+)\s+contributions?\b", text)
        if not self.active_id or not match:
            return
        count = int(match[1].replace(",", "").replace("No", "0"))
        if self.active_id == "summary":
            self.total = count
        else:
            self.counts[self.active_id] = count

    def calendar(self):
        if not 365 <= len(self.dates) <= 371 or self.dates.keys() - self.counts.keys():
            raise ValueError("Missing daily GitHub data")
        days = sorted((day, self.counts[key]) for key, day in self.dates.items())
        first = days[0][0]
        if first.weekday() != 6 or any(d != first + timedelta(days=i) for i, (d, _) in enumerate(days)):
            raise ValueError("Unexpected calendar dates")
        counts = [n for _, n in days]
        if sum(counts) != self.total:
            raise ValueError("Daily counts differ from the public total")
        return first, counts


def fetch_calendar():
    req = Request(CALENDAR, headers={"Accept-Language": "en", "User-Agent": "geo0apostolakis-profile"})
    parser = CalendarParser()
    with urlopen(req, timeout=4) as response:
        parser.feed(response.read(1_000_000).decode("utf-8"))
    parser.close()
    return parser.calendar()


def current_calendar():
    try:
        first, counts = fetch_calendar()
        return first, counts, False
    except (OSError, ValueError, HTTPException):
        saved = json.loads((ASSETS / "activity.json").read_text(encoding="utf-8"))
        return date.fromisoformat(saved["first"]), saved["counts"], True


def buildings():
    """Clip the four houses from one transparent sprite sheet. Reuse each symbol."""
    data = b64encode((ASSETS / "houses.webp").read_bytes()).decode("ascii")
    yield f'<image id="sheet" width="2172" height="724" href="data:image/webp;base64,{data}"/>'
    for level, x in enumerate((282, 810, 1334, 1885), start=1):
        yield (f'<g id="house{level}"><svg x="-7.5" y="-19" width="15" height="20" '
               f'viewBox="{x - 250} 0 500 666" overflow="hidden">'
               '<use href="#sheet"/></svg></g>')


def channel(counts):
    """Choose one row per week. Prefer open water, then gentle turns.

    Plan around next week's houses. The eighth candidate is a more expensive
    detour along the waterfront when there's no clear route between buildings.
    """
    routes = [(0, []) for _ in range(8)]
    for i in range(0, len(counts), 7):
        target = 3 + 1.9 * sin(i / 16)
        candidates = []
        for row in range(8):
            position = i + row
            cost, route = min(
                (cost + 1.2 * abs(prev - row), path)
                for prev, (cost, path) in enumerate(routes) if abs(prev - row) <= 1
            )
            if row == 7:
                cost += 20
            else:
                for dx, weight in ((0, 100), (-7, 9), (7, 9)):
                    index = position + dx
                    if 0 <= index < len(counts) and counts[index]:
                        cost += weight
            candidates.append((cost + (row - target) ** 2, route + [row]))
        routes = candidates
    return min(routes)[1]


def ferry(route, top, left, step, start):
    # Each week takes 300 ms. The wake follows the same turns a beat later.
    name = f"passage{start}"
    frames = []
    for i, row in enumerate(route):
        prev, following = route[max(0, i - 1)], route[min(len(route) - 1, i + 1)]
        y = top + 46 + 18 * (prev + 4 * row + following) / 6
        x = left + i * step
        if i == 0:
            frames.append(f"0% {{transform:translate(-36px,{y:g}px)}}")
        frames.append(f"{(i+3)/59:.4%} {{transform:translate({x:g}px,{y:g}px)}}")
    stop = f"{(len(route)+6)/59:.4%}," if len(route) < 53 else ""
    frames.append(f"{stop}100% {{transform:translate({x+100:g}px,{y:g}px)}}")
    yield f'<style>@keyframes {name} {{ {" ".join(frames)} }}</style>'
    base = start * 300 - 3570
    for i in range(8, 0, -1):
        yield (f'<g class="travel" style="animation-name:{name};animation-delay:{base + i * 120}ms">'
               f'<ellipse rx="{6 - .42*i:.1f}" ry="1.25" fill="#6bd3ff" opacity="{.85-i*.09:.2f}"/></g>')
    yield (f'<g class="travel" style="animation-name:{name};animation-delay:{base}ms">'
           '<use href="#tug" class="ship"/></g>')


def grid(first, counts, start, stop, top, left, step, route):
    homes = []
    month_x = -100
    for i in range(start, stop):
        x = left + (i - start) * step
        week = counts[i * 7:i * 7 + 7]
        end = first + timedelta(days=i * 7 + len(week) - 1)
        if (i == start or end.day <= 7) and x - month_x >= 41:
            yield f'<text x="{x:g}" y="{top + 19}" text-anchor="middle" fill="#adc4ed">{MONTHS[end.month-1]}</text>'
            month_x = x
        yield f'<g transform="translate({x:g} {top + 46})">'
        for day, count in enumerate(week):
            y = day * 18
            yield f'<use href="#site" y="{y}"/>'
            if count:
                level = bisect_right(LEVELS, count)
                homes.append(f'<g transform="translate({x:g} {top+46+y})">'
                             f'<g class="home" style="animation-delay:{i * 300 + day * 25 - 2780}ms">'
                             f'<use href="#house{level}"/></g></g>')
        yield "</g>"
    yield from ferry(route, top, left, step, start)
    yield from homes


def render(first, counts, compact=False, fallback=False):
    """53 weeks, Sunday first. On phones the year wraps after the first 26 weeks."""
    w, h = (460, 396) if compact else (900, 207)
    routes = [channel(counts[:182]), channel(counts[182:])] if compact else [channel(counts)]
    h += sum(20 for route in routes if 7 in route)
    last = first + timedelta(days=len(counts) - 1)
    total = sum(counts)
    active = sum(c > 0 for c in counts)
    end_date = f"{last.day} {MONTHS[last.month - 1]} {last.year}"
    caption = f"{total:,} contribution{'s' if total != 1 else ''}"
    subtitle = f"across {active} day{'s' if active != 1 else ''}"
    if fallback:
        subtitle = f"through {end_date}"
    out = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title description">
    <title id="title">{caption} {subtitle}</title>
    <desc id="description">GitHub activity for the year ending {end_date}. Each house is one active day.
    Blue roofs start at 1 contribution, turquoise at 5, red at 10 and gold at 20.</desc>
    <defs>
      <linearGradient id="bay" x1="0" x2=".95" y1="0" y2="1">
        <stop stop-color="#081431"/><stop offset=".58" stop-color="#0a2146"/><stop offset="1" stop-color="#061331"/>
      </linearGradient>
      <linearGradient id="step" x2="0" y2="1">
        <stop stop-color="#254675"/><stop offset="1" stop-color="#19305a"/>
      </linearGradient>
      <g id="site">
        <ellipse rx="5.6" ry="2.9" fill="#03122a"/>
        <ellipse cy="-1.7" rx="5.6" ry="2.5" fill="url(#step)"/>
      </g>
      {''.join(buildings())}
      <g id="tug">
        <ellipse rx="15" ry="3" cy="-.5" fill="#58bfff" opacity=".58"/>
        <ellipse rx="13" ry="1.9" fill="#b5ecff"/>
        <image x="-16.5" y="-20" width="33" height="22" href="data:image/webp;base64,{b64encode((ASSETS / 'tug.webp').read_bytes()).decode('ascii')}"/>
        <path d="M-23 0l11 -.3 13 1 -11 .7zM-16 3l18 -.4 -10 1.6z" fill="#e1faff"/>
        <g transform="translate(-7.3 -16)" fill="#b2dcff">
          <circle r="1.35" class="puff"/><circle r="1.2" class="puff" style="animation-delay:-.5s"/>
        </g>
      </g>
    </defs>
    <style>
      text {{ font: 500 12.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif }}
      .stat {{ font-size:19px; font-weight:650; letter-spacing:-.4px }}
      .sub {{ font-size:16px; font-weight:450; letter-spacing:-.1px }}
      .key {{ font-size:14px; font-weight:550 }}
      .travel {{ display:none }}
      @media (prefers-reduced-motion:no-preference) {{
        .home {{ animation:rise 17.7s linear infinite both }}
        .travel {{ display:inline; animation:17.7s linear infinite both }}
        .ship {{ animation:bob 1.9s ease-in-out infinite }}
        .puff {{ animation:steam 1s linear infinite }}
      }}
      @keyframes bob {{
        0%,100% {{transform:rotate(-4deg) translateY(.5px)}}
        53% {{transform:rotate(3deg) translateY(-.8px)}}
      }}
      @keyframes steam {{
        0% {{opacity:0; transform:translate(0,0)}}
        20% {{opacity:.97}}
        100% {{opacity:0; transform:translate(-9px,-7px) scale(2.1)}}
      }}
      @keyframes rise {{
        0%,5%,100% {{ transform:translateY(0);opacity:1 }}
        1.5% {{ transform:translateY(-2.5px);opacity:1 }}
        2.8% {{ transform:translateY(.25px);opacity:.9 }}
      }}
    </style>
    <rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="17.5" fill="url(#bay)" stroke="#264066"/>"""]
    if compact:
        out.extend(grid(first, counts, 0, 26, 4, 22, 16, routes[0]))
        second_top = 186 if 7 in routes[0] else 166
        out.extend(grid(first, counts, 26, 53, second_top, 22, 16, routes[1]))
    else:
        out.extend(grid(first, counts, 0, 53, 6, 27.5, 16.25, routes[0]))
    y = h - (47 if compact else 17)
    out.append(f'<text class="stat" x="22" y="{y}" fill="#f3f7ff">{caption}'
               f'<tspan class="sub" dx="6" fill="#c0d7fa">{subtitle}</tspan></text>')
    for i, level in enumerate(LEVELS):
        x = (30 if compact else w - 257) + i * 64
        out.append(f'<use href="#house{i+1}" x="{x}" y="{h-16}"/>'
                   f'<text class="key" x="{x+14}" y="{h-17}" fill="#d4e5ff">{level}+</text>')
    out.append("</svg>")
    return "\n".join(out)


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        compact = url.path == "/compact.svg" or parse_qs(url.query).get("compact") == ["1"]
        first, counts, fallback = current_calendar()
        body = render(first, counts, compact, fallback).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", "public, max-age=300")
        self.send_header("Vercel-CDN-Cache-Control", "s-maxage=300" if fallback else "s-maxage=3600, stale-while-revalidate=86400")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    do_HEAD = do_GET
