#!/usr/bin/env python3
"""Build a self-contained, script-free SVG. Run from any directory with Python 3."""
from base64 import b64encode
from pathlib import Path
from random import Random
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FLIGHT = (
    "M-35 45 C90 13 223 -1 319 82 "
    "C428 143 433 9 369 39 C306 69 393 147 491 68 "
    "C544 25 588 50 630 83"
)


def atmosphere():
    """Light sources and reflections in 900 x 300 scene coordinates."""
    rand = Random(2020)
    # Keep bright stars off the name, trees and temple.
    for i in range(54):
        x = rand.randrange(10, 885)
        horizon = 46 if x < 280 else 110 if x < 430 else 70 if x < 588 else 26
        y = rand.randrange(8, horizon)
        size = rand.choice((0.4, 0.5, 0.6, 0.85))
        yield (f'<circle class="twinkle" cx="{x}" cy="{y}" r="{size}" fill="#deedff" '
               f'style="animation-delay:-{i * 19 % 51 / 10}s"/>')
    for i, (x, y) in enumerate(((65, 26), (240, 33), (318, 56), (455, 30),
                                (546, 74), (593, 20), (840, 35))):
        yield (f'<use href="#spark" x="{x}" y="{y}" class="twinkle" '
               f'style="animation-delay:-{i * 13 % 47 / 10}s"/>')
    for i, (x, y) in enumerate(((340, 246), (390, 239), (414, 242), (465, 243),
                                (506, 241), (516, 240), (539, 230), (626, 205),
                                (669, 225), (737, 239), (808, 205), (844, 241))):
        yield (f'<use href="#lamp" x="{x}" y="{y}" class="glow" '
               f'style="animation-delay:-{i * 17 % 42 / 10}s"/>')
    # One small wave train for each group of lamps.
    for i, x in enumerate((339, 382, 417, 449, 481, 510, 610, 669, 741, 853)):
        yield (f'<g transform="translate({x} 0)"><g class="ripple" '
               f'style="animation-delay:-{i * 43 % 28 / 10}s">')
        for _ in range(6):
            dx, y, w = rand.randrange(-7, 7), rand.randrange(274, 301), rand.randrange(3, 11)
            yield f'<path d="M{dx} {y}l{w} -.6 -1 1Z" fill="#fff5c5"/>'
        yield "</g></g>"


def render():
    photo = b64encode((ASSETS / "athens.webp").read_bytes()).decode("ascii")
    lettering = ET.parse(ASSETS / "wordmark.svg")
    paths = {p.get("id"): p.get("d") for p in lettering.findall("{*}path")}
    scene = (ASSETS / "scene.svg.in").read_text(encoding="utf-8")
    fields = {
        "SKYLINE": f"data:image/webp;base64,{photo}",
        "NAME": paths["name"],
        "LOCATION": paths["location"],
        "ATMOSPHERE": "\n".join(atmosphere()),
        "FLIGHT": FLIGHT,
    }
    for key, value in fields.items():
        scene = scene.replace("{{" + key + "}}", value)
    ET.fromstring(scene)
    return scene


if __name__ == "__main__":
    (ROOT / "banner.svg").write_text(render(), encoding="utf-8")
