"""Pixel canvas for the kolobok house: scenes are painted at 1/3 size (one canvas pixel = 3 screen pixels,
the same density as the kolobok smileys at 3x), lit by lamps or daylight with ordered dithering, and
embedded into the card as one small PNG."""
import base64
import io

import numpy as np
from PIL import Image, ImageDraw

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16


def rgb(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


def mix(a, b, k):
    a, b = rgb(a), rgb(b)
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def lit(c, k):
    """Lighter (k > 0, towards white) or darker (k < 0, towards black) tone of a colour."""
    return mix(c, (255, 255, 255), k) if k >= 0 else mix(c, (0, 0, 0), -k)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.glow = Image.new("L", (w, h), 0)  # 255: the pixel shines by itself and ignores the room light
        self.dg = ImageDraw.Draw(self.glow)
        self.occ = np.ones((h, w), dtype=np.float32)  # cast shadows, multiplied into the light
        self.lights = []

    # ---- shapes
    def rect(self, x, y, w, h, c, glow=0):
        if w <= 0 or h <= 0:
            return
        box = (x, y, x + w - 1, y + h - 1)
        self.d.rectangle(box, fill=rgb(c) + (255,))
        self.dg.rectangle(box, fill=glow)

    def px(self, x, y, c, glow=0):
        self.rect(x, y, 1, 1, c, glow)

    def box(self, x, y, w, h, face, ink=None, hi=None, lo=None, glow=0):
        """Block with a 1px outline and optional light top-left / dark bottom-right edges."""
        if ink is not None:
            self.rect(x, y, w, h, ink, glow)
            x, y, w, h = x + 1, y + 1, w - 2, h - 2
        self.rect(x, y, w, h, face, glow)
        if lo is not None:
            self.rect(x, y + h - 1, w, 1, lo, glow)
            self.rect(x + w - 1, y, 1, h, lo, glow)
        if hi is not None:
            self.rect(x, y, w - 1, 1, hi, glow)
            self.rect(x, y, 1, h - 1, hi, glow)

    def ellipse(self, cx, cy, rx, ry, c, glow=0):
        box = (cx - rx, cy - ry, cx + rx, cy + ry)
        self.d.ellipse(box, fill=rgb(c) + (255,))
        self.dg.ellipse(box, fill=glow)

    def poly(self, pts, c, glow=0):
        self.d.polygon(pts, fill=rgb(c) + (255,))
        self.dg.polygon(pts, fill=glow)

    def line(self, x0, y0, x1, y1, c, glow=0):
        self.d.line((x0, y0, x1, y1), fill=rgb(c) + (255,))
        self.dg.line((x0, y0, x1, y1), fill=glow)

    def art(self, rows, pal, x, y, flip=False, glow=0):
        """Sprite from text rows: each character is a key of `pal`; '.' and ' ' are transparent."""
        for r, row in enumerate(rows):
            if flip:
                row = row[::-1]
            for c, ch in enumerate(row):
                if ch not in ". ":
                    self.px(x + c, y + r, pal[ch], glow)

    def paste(self, img, x, y, glow=0):
        img = img.convert("RGBA")
        self.im.alpha_composite(img, (x, y))
        mask = img.getchannel("A").point(lambda a: 255 if a else 0)
        self.glow.paste(Image.new("L", img.size, glow), (x, y), mask)

    def erase(self, x, y, w, h):
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=(0, 0, 0, 0))

    def clip_poly(self, pts):
        """Keep only what lies inside the polygon (the rest turns transparent)."""
        mask = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(mask).polygon(pts, fill=255)
        a = np.minimum(np.asarray(self.im.getchannel("A")), np.asarray(mask))
        self.im.putalpha(Image.fromarray(a))

    # ---- light
    def shade(self, x, y, w, h, k=.7):
        x0, y0 = max(0, x), max(0, y)
        self.occ[y0:max(0, y + h), x0:max(0, x + w)] *= k

    def shade_ellipse(self, cx, cy, rx, ry, k=.7):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        self.occ[((xx - cx) / max(rx, 1)) ** 2 + ((yy - cy) / max(ry, 1)) ** 2 <= 1] *= k

    def light(self, x, y, radius, colour=(1.0, .82, .55), power=1.0, sx=1.0, sy=1.0):
        """Lamp at (x, y): falls off to nothing at `radius`; sx/sy stretch the pool of light."""
        self.lights.append((x, y, radius, colour, power, sx, sy))

    def render(self, ambient=(1.0, 1.0, 1.0), levels=7, colours=None):
        a = np.asarray(self.im).astype(np.float32)
        base, alpha = a[..., :3], a[..., 3]
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        light = np.zeros((self.h, self.w, 3), dtype=np.float32) + np.array(ambient, dtype=np.float32)
        for x, y, radius, colour, power, sx, sy in self.lights:
            d = np.sqrt(((xx - x) / sx) ** 2 + ((yy - y) / sy) ** 2) / radius
            f = np.clip(1 - d, 0, 1) ** 1.6 * power
            light += f[..., None] * np.array(colour, dtype=np.float32)
        light *= self.occ[..., None]
        # banded light with dithered edges, the way 16-bit games shade a room
        thr = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w, None]
        light = np.floor(light * levels + thr) / levels
        out = np.clip(base * np.clip(light, 0, 1.35), 0, 255)
        g = (np.asarray(self.glow).astype(np.float32) / 255)[..., None]
        out = out * (1 - g) + base * g
        res = Image.fromarray(np.dstack([out, alpha]).astype(np.uint8), "RGBA")
        if colours:
            q = res.convert("RGB").quantize(colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGBA")
            q.putalpha(res.getchannel("A"))
            res = q
        return res


def png_uri(im):
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
