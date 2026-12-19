"""The README block of the house: the floors stacked without gaps, each one a link, then the kiosks."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "README.md"
WAKATIME = "https://wakatime.com/@DverkaSK"
PLAYLIST_URL = "https://music.yandex.ru/users/itsfunkylegend/playlists/1002"
LINKS = {"spigot": "https://www.spigotmc.org/members/dverkask.1954357/", "modrinth": "https://modrinth.com/user/DverkaSK",
         "wakatime": WAKATIME}


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def themed(name, alt, attrs=""):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="cards/house-{name}-dark.svg" />'
            f'<img src="cards/house-{name}-light.svg" alt="{esc(alt)}"{attrs} /></picture>')


def block(alts):
    """alts: {floor name: alt text}. The floors sit in one paragraph with nothing between the tags, so they touch."""
    floors = [("roof", "https://github.com/DverkaSK?tab=repositories"), ("languages", WAKATIME), ("editors", WAKATIME), ("tv", WAKATIME),
              ("music", PLAYLIST_URL), ("hall", WAKATIME)]
    top = ' align="top"'
    house = "".join(f'<a href="{url}">{themed(name, alts[name], top)}</a>' for name, url in floors)
    kiosks = "\n  ".join(f'<a href="{LINKS[k]}">{themed("kiosk-" + k, alts["kiosk-" + k])}</a>'
                         for k in ("spigot", "modrinth", "wakatime"))
    return (f'<!-- house:start -->\n<p align="center">{house}</p>\n\n<p align="center">\n  {kiosks}\n</p>\n<!-- house:end -->')


def update(alts):
    text = README.read_text(encoding="utf-8")
    new, n = re.subn(r"<!-- house:start -->.*?<!-- house:end -->", lambda _: block(alts), text, flags=re.S)
    if n and new != text:
        README.write_text(new, encoding="utf-8", newline="\n")
    return bool(n)
