"""Preview the AI Models messenger card (player/messenger_card.py) with real WakaTime numbers.

python preview_messenger.py [seed ...]  -> messenger/seed-N-{dark,light}.svg + preview-messenger.html
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE / "player"))
from messenger_card import card_svg  # noqa: E402


def main(argv):
    seeds = argv or ["1", "2", "3", "4"]
    models = json.loads((ROOT / "cards" / "wakatime.json").read_text(encoding="utf-8"))["all_time"]["models"]
    out = HERE / "messenger"
    out.mkdir(exist_ok=True)
    for sd in seeds:
        for theme in ("dark", "light"):
            (out / f"seed-{sd}-{theme}.svg").write_text(card_svg(models, theme == "dark", sd), encoding="utf-8")
    rows = lambda th: "".join(f'<p align="center"><img src="messenger/seed-{sd}-{th}.svg"></p>' for sd in seeds)
    (HERE / "preview-messenger.html").write_text(f"""<!doctype html><meta charset="utf-8"><title>messenger</title>
<style>body{{margin:0;font:16px sans-serif}} .dark{{background:#0d1117}} .light{{background:#fff}}
section{{padding:20px 0}} article{{max-width:838px;margin:0 auto}} p{{margin:0 0 16px}} img{{max-width:100%}}</style>
<section class="dark"><article>{rows("dark")}</article></section>
<section class="light"><article>{rows("light")}</article></section>""", encoding="utf-8")
    print("ok", seeds)


if __name__ == "__main__":
    main(sys.argv[1:])
