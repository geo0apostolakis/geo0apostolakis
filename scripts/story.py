#!/usr/bin/env python3
"""Build a desktop and a phone version of the six illustrated milestones."""
from base64 import b64encode
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
# The view boxes use native art coordinates, independent of WebP resolution.
MILESTONES = [
    ("Origami", "2020", "33 0 510 490"),
    ("Python", "2024", "508 30 492 460"),
    ("Reselling", "2024", "1010 22 510 470"),
    ("AI agency", "2025", "20 476 500 510"),
    ("Investing", "2026", "492 490 492 510"),
    ("Poomly", "Now", "990 487 540 528"),
]


def render(compact=False):
    width, height, cols = (450, 332, 3) if compact else (900, 174, 6)
    rand = Random(2026)
    art = b64encode((ROOT / "assets/story.webp").read_bytes()).decode("ascii")
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="story">
  <title id="story">{', '.join(name+' ('+year+')' for name,year,_ in MILESTONES)}</title>
  <defs>
    <image id="objects" width="1536" height="1024" href="data:image/webp;base64,{art}"/>
    <!-- A wing and the laptop's front corner cross the same column at different heights. -->
    <clipPath id="crane"><path d="M0 0H540V300H490V490H0Z"/></clipPath>
    <clipPath id="laptop"><path d="M540 0H1010V490H500V300H540Z"/></clipPath>
    <linearGradient id="sky" x2="1" y2=".6">
      <stop stop-color="#081431"/><stop offset=".57" stop-color="#0b2148"/><stop offset="1" stop-color="#071435"/>
    </linearGradient>
    <radialGradient id="sun">
      <stop stop-color="#ffce72" stop-opacity=".85"/><stop offset="1" stop-color="#ff9546" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <style>
    text {{ font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif; text-anchor:middle }}
    .name {{ font-size:17px;font-weight:650;letter-spacing:-.25px;fill:#f4f8ff }}
    .year {{ font-size:14px;font-weight:500;fill:#afc5ea }}
    @media (prefers-reduced-motion:no-preference) {{
      .dot {{ animation:spark 12s linear infinite both }}
      .shine {{ animation:light 12s linear infinite both }}
    }}
    @keyframes spark {{
      0%,22%,100% {{opacity:.06}}
      8% {{opacity:1}}
    }}
    @keyframes light {{
      0%,22%,100% {{opacity:0}}
      8% {{opacity:.55}}
    }}
  </style>
  <rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="17.5" fill="url(#sky)" stroke="#28446e"/>"""]
    for _ in range(90):
        x, y = rand.randint(12, width - 12), rand.randint(9, height - 12)
        if y % 157 < 98:
            svg.append(f'<circle cx="{x}" cy="{y}" r="{rand.choice((.5,.7,1))}" fill="#b7e5ff" opacity="{rand.random()*.65:.2f}"/>')
    for row in range(6 // cols):
        y = 107 + row * 157
        svg.append(f'<path d="M75 {y}h{width-150}" stroke="#7394c5" opacity=".6" stroke-dasharray="2 4" stroke-linecap="round"/>')
    for i, (name, year, box) in enumerate(MILESTONES):
        x, y = 75 + (i % cols) * 150, 107 + (i // cols) * 157
        clip = (' clip-path="url(#crane)"', ' clip-path="url(#laptop)"')[i] if i < 2 else ""
        svg.append(f"""  <g transform="translate({x} {y})">
    <circle class="shine" cy="-49" r="55" opacity=".15" fill="url(#sun)" style="animation-delay:{i*2-1}s"/>
    <svg x="-42" y="-93" width="84" height="84" viewBox="{box}" overflow="hidden"><use href="#objects"{clip}/></svg>
    <circle class="dot" r="14" fill="url(#sun)" style="animation-delay:{i*2-1}s"/>
    <circle r="4" fill="#ffbe63" stroke="#05183b" stroke-width="1.5"/>
    <text class="name" y="24">{name}</text>
    <text class="year" y="44">{year}</text>
  </g>""")
    svg.append("</svg>\n")
    return "\n".join(svg)


if __name__ == "__main__":
    (ROOT / "story.svg").write_text(render(), encoding="utf-8")
    (ROOT / "story-mobile.svg").write_text(render(True), encoding="utf-8")
