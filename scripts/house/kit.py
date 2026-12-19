"""SVG side of the kolobok house: the lit pixel scene as a PNG, and on top of it crisp pixel-font text,
logos, the animated koloboks and small CSS animations (smoke, snow, blinking lights)."""
import base64
import io
import random
from pathlib import Path

from PIL import Image

from pix import Canvas, png_uri, rgb

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
ICONS = HERE.parents[1] / "icons"
S = 3            # screen pixels per canvas pixel
FS = 16          # Press Start 2P: native 8px, doubled

_cache = {}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hexc(c):
    return c if isinstance(c, str) else "#" + "".join(f"{v:02x}" for v in rgb(c))


def data_uri(path):
    path = Path(path)
    if path not in _cache:
        mime = {".svg": "image/svg+xml", ".png": "image/png", ".gif": "image/gif", ".woff": "font/woff",
                ".webp": "image/webp"}[path.suffix.lower()]
        _cache[path] = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
    return _cache[path]


def font_face():
    return f'@font-face {{ font-family: "PS2P"; src: url({data_uri(ASSETS / "fonts" / "PressStart2P-subset.woff")}) format("woff"); }}'


def text(x, y, s, fill, size=FS, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="PS2P" font-size="{size}" fill="{hexc(fill)}" '
            f'text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{hexc(fill)}"{extra}/>'


def image(href, x, y, w, h, pixel=False, extra=""):
    style = ' style="image-rendering:pixelated"' if pixel else ""
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}"{style} href="{href}"{extra}/>'


def logo(file, x, y, size, extra=""):
    """A logo from icons/ as it is (vector stays vector)."""
    return image(data_uri(ICONS / file), x, y, size, size, extra=extra)


def sprite_info(name):
    """(path, width, height, lowest opaque row + 1, leftmost and rightmost opaque columns) over all frames."""
    key = ("sprite", name)
    if key not in _cache:
        path = ASSETS / "koloboks" / f"{name}.png"
        im = Image.open(path)
        low, left, right = 0, im.width, 0
        for i in range(getattr(im, "n_frames", 1)):
            im.seek(i)
            box = im.convert("RGBA").getchannel("A").getbbox()
            if box:
                low, left, right = max(low, box[3]), min(left, box[0]), max(right, box[2])
        _cache[key] = (path, im.width, im.height, low, left, right)
    return _cache[key]


class Card:
    """One floor of the house. `cv` is the scene behind the koloboks, `front` what stands before them."""

    def __init__(self, w, h, title, dark):
        self.cv = Canvas(w, h)
        self.front = Canvas(w, h)
        self.W, self.H = w * S, h * S
        self.title, self.dark = title, dark
        self.mid, self.over, self.css, self.defs = [], [], [], []
        self.ambient = (1.0, 1.0, 1.0)
        self.n = 0

    def key(self, prefix="k"):
        self.n += 1
        return f"{prefix}{self.n}"

    def kolobok(self, name, cx=None, base=0, flip=False, layer=None, scale=S, left=None, extra=""):
        """The smiley standing with its feet on canvas row `base`, centred on canvas column `cx`
        (or with the left edge of its picture on column `left`)."""
        path, w, h, low, lft, right = sprite_info(name)
        mid = (lft + right) / 2
        x = round(left * S) if left is not None else round(cx * S - mid * scale)
        y = round(base * S - low * scale)
        tr = f' transform="translate({2 * x + w * scale} 0) scale(-1 1)"' if flip else ""
        night = ' filter="url(#night)"' if self.dark else ""
        (self.mid if layer is None else layer).append(
            f'<image x="{x}" y="{y}" width="{w * scale}" height="{h * scale}" style="image-rendering:pixelated" '
            f'href="{data_uri(path)}"{tr}{night}{extra}/>')

    def light(self, *a, **kw):
        self.cv.light(*a, **kw)
        self.front.lights = self.cv.lights

    # ---- small animations (positions in screen pixels)
    def blink(self, el, dur, delay=0.0, on=.5, layer=None):
        k = self.key("b")
        self.css.append(f".{k} {{ animation: {k} {dur}s steps(1) {delay:.2f}s infinite; }} "
                        f"@keyframes {k} {{ 0% {{ opacity: 1; }} {on * 100:.1f}% {{ opacity: 0; }} }}")
        (self.over if layer is None else layer).append(f'<g class="{k}">{el}</g>')

    def rise(self, el, dx, dy, dur, delay=0.0, steps=8, peak=.8, layer=None):
        """Something drifting off and fading: steam, smoke, notes, sleepy Zs."""
        k = self.key("r")
        self.css.append(f".{k} {{ opacity: 0; animation: {k} {dur}s steps({steps}) {delay:.2f}s infinite; }} "
                        f"@keyframes {k} {{ 0% {{ opacity: 0; transform: translate(0, 0); }} 15% {{ opacity: {peak}; }} "
                        f"70% {{ opacity: {peak}; }} 100% {{ opacity: 0; transform: translate({dx}px, {dy}px); }} }}")
        (self.over if layer is None else layer).append(f'<g class="{k}">{el}</g>')

    def snow(self, x, y, w, h, n, colour, seed=1, layer=None, size=S, clip=None):
        """Snowflakes falling through the box (screen pixels), clipped to it or to the polygon `clip`."""
        rnd = random.Random(seed)
        k = self.key("s")
        shape = (f'<polygon points="{" ".join(f"{a},{b}" for a, b in clip)}"/>' if clip else
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>')
        self.defs.append(f'<clipPath id="{k}">{shape}</clipPath>')
        flakes = []
        for i in range(n):
            fx = x + rnd.randrange(0, max(1, w // size)) * size
            dur = rnd.uniform(5, 11) * h / 200 + 2
            drift = rnd.choice((-1, 1)) * rnd.randrange(2, 8) * size
            fk = f"{k}f{i}"
            self.css.append(f".{fk} {{ animation: {fk} {dur:.1f}s steps({max(4, h // size)}) {-rnd.uniform(0, dur):.1f}s infinite; }} "
                            f"@keyframes {fk} {{ from {{ transform: translate(0, {-size * 2}px); }} "
                            f"to {{ transform: translate({drift}px, {h + size}px); }} }}")
            flakes.append(f'<rect class="{fk}" x="{fx}" y="{y}" width="{size}" height="{size}" fill="{hexc(colour)}"/>')
        (self.over if layer is None else layer).append(f'<g clip-path="url(#{k})">{"".join(flakes)}</g>')

    def svg(self, levels=None, colours=None):
        levels = levels or (10 if self.dark else 28)
        back = png_uri(self.cv.render(self.ambient, levels, colours))
        front = self.front.render(self.ambient, levels, colours)
        front_img = image(png_uri(front), 0, 0, self.W, self.H, True) if front.getbbox() else ""
        if self.dark:
            # koloboks at night: a little dimmer and warmer, as if lit by the room and not by a forum page
            self.defs.append('<filter id="night" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" '
                             'values=".86 0 0 0 0  0 .80 0 0 0  0 0 .74 0 0  0 0 0 1 0"/></filter>')
        style = ("<style>" + font_face() + " " + " ".join(self.css) +
                 " @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }</style>")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}" '
                f'shape-rendering="crispEdges"><title>{esc(self.title)}</title>{style}<defs>{"".join(self.defs)}</defs>'
                f'{image(back, 0, 0, self.W, self.H, True)}{"".join(self.mid)}{front_img}{"".join(self.over)}</svg>\n')


def pixel_image(src, n, colours=32):
    """Any picture (data URI or PIL image) squeezed to n x n pixels with a small palette: pixel art, not a photo."""
    if isinstance(src, str):
        src = Image.open(io.BytesIO(base64.b64decode(src.split(",", 1)[1])))
    im = src.convert("RGB").resize((n, n), Image.BOX)
    return im.quantize(colours, dither=Image.Dither.NONE).convert("RGBA")
