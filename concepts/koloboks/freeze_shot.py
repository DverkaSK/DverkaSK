"""Screenshot SVG cards inline with all animations frozen at T seconds.

python freeze_shot.py T OUT.png card1.svg [card2.svg ...]
"""
import subprocess
import sys
from pathlib import Path

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"


def main(argv):
    t, png, files = float(argv[0]), Path(argv[1]), argv[2:]
    svgs = "".join(f'<div style="margin:6px">{Path(f).read_text(encoding="utf-8")}</div>' for f in files)
    page = png.with_suffix(".html")
    page.write_text('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#0d1117">' + svgs +
                    f'<script>document.fonts.ready.then(()=>{{for(const a of document.getAnimations()){{a.pause();a.currentTime={t * 1000};}}}})</script>',
                    encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", f"--user-data-dir={png.parent / 'chr_freeze'}", "--hide-scrollbars",
                    f"--window-size=860,{len(files) * 500}", "--virtual-time-budget=2000", f"--screenshot={png}", page.as_uri()],
                   capture_output=True)
    print(png)


if __name__ == "__main__":
    main(sys.argv[1:])
