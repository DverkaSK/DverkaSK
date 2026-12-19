"""Preview the playlist room scene (player/room_card.py). python preview_room.py [seed ...]"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE / "player"))
from room_card import card_svg  # noqa: E402


def main(argv):
    seeds = [int(x) for x in argv] or [1, 5, 6, 7]
    tracks = json.loads((ROOT / "cards" / "playlist.json").read_text(encoding="utf-8"))
    out = HERE / "room"
    out.mkdir(exist_ok=True)
    for sd in seeds:
        pick = random.Random(sd).sample(tracks, 5)
        for theme in ("dark", "light"):
            (out / f"seed-{sd}-{theme}.svg").write_text(card_svg(pick, "Stood the test of time", theme == "dark"), encoding="utf-8")
    rows = lambda th: "".join(f'<p align="center"><img src="room/seed-{sd}-{th}.svg"></p>' for sd in seeds)
    (HERE / "preview-room.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>room</title>
<style>body{{margin:0}} .dark{{background:#0d1117}} .light{{background:#fff}}
section{{padding:20px 0}} article{{max-width:838px;margin:0 auto}} p{{margin:0 0 16px}} img{{max-width:100%}}</style>
<section class="dark"><article>{rows("dark")}</article></section>
<section class="light"><article>{rows("light")}</article></section>""", encoding="utf-8")
    print("ok", seeds)


if __name__ == "__main__":
    main(sys.argv[1:])
