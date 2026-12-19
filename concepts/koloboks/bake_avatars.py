"""Bakes model logos from icons/ into tiny pixel avatars (assets/avatars/<logo>.png) for the messenger card.
Needs Chrome (local only); CI just reads the PNGs. python bake_avatars.py"""
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "player" / "assets" / "avatars"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
LOGOS = ["claude", "openai", "gemini", "opencode", "deepseek", "grok", "qwen"]
PX = 14  # logo size in sprite pixels
SS = 8   # rendered this many times larger, then averaged down


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cell = (PX + 2) * SS
    imgs = "".join(f'<img src="{(ROOT / "icons" / f"{n}.svg").as_uri()}" style="position:absolute;left:{i * cell}px;top:0;width:{PX * SS}px;height:{PX * SS}px">'
                   for i, n in enumerate(LOGOS))
    page = HERE / "_avatars.html"
    page.write_text(f'<!doctype html><body style="margin:0;background:transparent">{imgs}</body>', encoding="utf-8")
    shot = HERE / "_avatars.png"
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={HERE / 'chr_avatars'}", "--hide-scrollbars",
                    "--default-background-color=00000000", "--force-device-scale-factor=1",
                    f"--window-size={len(LOGOS) * cell},{cell}", "--virtual-time-budget=1000", f"--screenshot={shot}", page.as_uri()],
                   capture_output=True)
    sheet = Image.open(shot).convert("RGBA")
    for i, n in enumerate(LOGOS):
        im = sheet.crop((i * cell, 0, i * cell + PX * SS, PX * SS)).resize((PX, PX), Image.BOX)
        px = im.load()
        for y in range(PX):  # hard pixels: a partly covered pixel either belongs to the logo or not
            for x in range(PX):
                r, g, b, a = px[x, y]
                px[x, y] = (r, g, b, 255) if a >= 100 else (0, 0, 0, 0)
        im.save(OUT / f"{n}.png")
    page.unlink()
    shot.unlink()
    print("baked", LOGOS)


if __name__ == "__main__":
    main()
