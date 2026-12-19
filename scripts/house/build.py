"""Renders the koloboks' house (every README card) from cards/wakatime.json and cards/playlist.json
and refreshes the README block between <!-- house:start --> and <!-- house:end -->.

python scripts/house/build.py [scene ...] [--seed N] [--date YYYY-MM-DD] [--preview]
    scene ...   only these (roof, languages, editors, tv, music, hall, kiosk-spigot, kiosk-modrinth, kiosk-wakatime)
    --seed      fixed pick of playlist tracks (default: random, as on every scheduled run)
    --date      render as if it were that day (season, moon, calendar)
    --preview   also write concepts/koloboks/preview-house.html, the README as GitHub shows it in both themes
    --out DIR   write the cards into DIR and do not touch the README (to try other dates and seeds)
"""
import argparse
import datetime
import json
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import outside  # noqa: E402
import readme  # noqa: E402
import scenes  # noqa: E402
import stack  # noqa: E402
from scenes import hrs, pct, short  # noqa: E402

CARDS = ROOT / "cards"
PLAYLIST = "Stood the test of time"
TRACKS = 5


def top(items, fmt, n=6):
    total = sum(v for _, v in items) or 1
    return ", ".join(f"{name} {fmt(v)} ({pct(v / total)})" for name, v in items[:n])


def build(only=None, date=None, seed=None, out=None):
    """out: write the cards there and leave the README alone (for trying dates and seeds)."""
    date = date or datetime.date.today()
    waka = json.loads((CARDS / "wakatime.json").read_text(encoding="utf-8"))
    at, week = waka.get("all_time", {}), waka.get("week", {})
    langs = [(e["name"], e["seconds"]) for e in at.get("languages", [])]
    eds = [(e["name"], e["seconds"]) for e in at.get("editors", [])]
    models = at.get("models", [])
    daily = [(d["date"], d["seconds"]) for d in week.get("days", [])]
    ai, human = week.get("ai_lines", 0), week.get("human_lines", 0)
    tracks = random.Random(seed).sample(json.loads((CARDS / "playlist.json").read_text(encoding="utf-8")), TRACKS)
    total_h = f"{at.get('total_seconds', 0) / 3600:,.0f} HRS"
    jobs = {
        "roof": lambda dark: outside.roof(stack.BEFORE_2026, date, dark),
        "languages": lambda dark: scenes.languages(langs, date, dark),
        "editors": lambda dark: scenes.editors(eds, date, dark, sum(sec for _, sec in daily) / 3600),
        "tv": lambda dark: scenes.living_room(ai, human, daily, date, dark),
        "music": lambda dark: scenes.music_room(tracks, PLAYLIST, date, dark),
        "hall": lambda dark: scenes.hall(models, date, dark),
        "kiosk-spigot": lambda dark: outside.kiosk("spigot", date, dark),
        "kiosk-modrinth": lambda dark: outside.kiosk("modrinth", date, dark),
        "kiosk-wakatime": lambda dark: outside.kiosk("wakatime", date, dark, total_h),
    }
    for name, render in jobs.items():
        if only and name not in only:
            continue
        for theme in ("dark", "light"):
            (Path(out or CARDS) / f"house-{name}-{theme}.svg").write_text(render(theme == "dark"), encoding="utf-8", newline="\n")
        print("built", name)
    if out:
        return None

    week_h = sum(sec for _, sec in daily) / 3600
    days = ", ".join(f"{time.strftime('%a', time.strptime(d, '%Y-%m-%d'))} {sec / 3600:.1f}h" for d, sec in daily)
    lines = sum(m["lines"] for m in models) or 1
    alts = {
        "roof": "DverkaSK. My stack before 2026: " + ", ".join(n for n, _ in stack.BEFORE_2026),
        "languages": f"Languages, all time: {hrs(sum(v for _, v in langs))} across {len(langs)} languages. " + top(langs, hrs),
        "editors": f"Editors & tools, all time: {hrs(sum(v for _, v in eds))} in {len(eds)} tools. " + top(eds, hrs),
        "tv": (f"AI coding this week: {ai / ((ai + human) or 1) * 100:.0f}% of changed lines are by AI "
               f"(AI {short(ai)}, me {short(human)}), {week_h:.0f}h coded: {days}. "
               "My stack after 2026: " + ", ".join(n for n, _ in stack.AFTER_2026)),
        "music": PLAYLIST + ": " + "; ".join(f"{', '.join(a['name'] for a in tr.get('artists', []))} — {tr['title']}" for tr in tracks),
        "hall": f"AI models, all time: {short(lines)} lines written with AI. " + top([(m["name"], m["lines"]) for m in models], short),
        "kiosk-spigot": "Spigot", "kiosk-modrinth": "Modrinth", "kiosk-wakatime": f"WakaTime: {total_h.lower()}",
    }
    print("README", "updated" if readme.update(alts) else "has no house markers")
    return alts


def preview():
    """The README the way GitHub lays it out, in both themes, to look at before pushing."""
    md = (ROOT / "README.md").read_text(encoding="utf-8")
    body = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    body = re.sub(r'(src|srcset)="(?!https?:|data:|/|\.\./)', r'\1="../../', body)   # the page lives two folders down

    def pick(theme):
        def one(m):
            return m.group(3).replace(m.group(2), m.group(1)) if theme == "dark" else m.group(3)
        return re.sub(r'<picture><source media="\(prefers-color-scheme: dark\)" srcset="([^"]+)" />(?=<img src="([^"]+)")(<img[^>]+>)</picture>',
                      one, body)

    page = f"""<!doctype html><meta charset="utf-8"><title>README preview</title>
<style>
body {{ margin: 0; font: 16px/1.5 -apple-system, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }}
section {{ padding: 32px 0 48px; }} .dark {{ background: #0d1117; color: #f0f6fc; }} .light {{ background: #fff; color: #1f2328; }}
article {{ width: 838px; margin: 0 auto; }} article p {{ margin: 0 0 16px; }} article img {{ max-width: 100%; box-sizing: content-box; }}
a {{ color: #4493f8; }} h6 {{ width: 838px; margin: 0 auto 12px; font-size: 12px; opacity: .5; letter-spacing: .1em; }}
</style>
<section class="dark"><h6>GITHUB DARK</h6><article>{pick("dark")}</article></section>
<section class="light"><h6>GITHUB LIGHT</h6><article>{pick("light")}</article></section>
"""
    out = ROOT / "concepts" / "koloboks" / "preview-house.html"
    out.write_text(page, encoding="utf-8", newline="\n")
    print("preview", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes", nargs="*")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--date", type=datetime.date.fromisoformat)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    build(a.scenes or None, a.date, a.seed, a.out)
    if a.preview:
        preview()
