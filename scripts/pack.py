"""Turns the frames from render.mjs into assets/. Run: uv run --with pillow python scripts/pack.py <frames>"""
import sys
from pathlib import Path
from PIL import Image

src, out = Path(sys.argv[1]), Path(__file__).resolve().parent.parent / "assets"
out.mkdir(exist_ok=True)
for name in ("banner", "banner-phone"):
    frames = [Image.open(p).convert("RGBA") for p in sorted(src.glob(name + "-[0-9]*.png"))]
    frames[0].save(out / f"{name}.webp", save_all=True, append_images=frames[1:], duration=80, loop=0, quality=62, method=4)
    frames[0].save(out / f"{name}-still.webp", quality=84, method=6)
for name in ("talk", "talk-phone"):
    Image.open(src / f"{name}-000.png").save(out / f"{name}.webp", quality=84, method=6)
for p in src.glob("card-*.png"):
    Image.open(p).save(out / f"{p.stem}.webp", quality=84, method=6)
for p in src.glob("pill-*.png"):
    Image.open(p).save(out / p.name, optimize=True)
