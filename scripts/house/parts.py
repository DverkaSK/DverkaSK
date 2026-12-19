"""Things the koloboks' house is built from: the shell of a floor, walls, floors, windows, lamps and furniture.
All sizes are canvas pixels (x3 on screen)."""
import math
import random

from kit import S, hexc, rect as srect
from pix import lit, mix, rgb as rgb_of  # noqa: F401

INK = (40, 28, 30)
BRICK, BRICK_HI, BRICK_LO = (168, 88, 66), (190, 110, 82), (122, 60, 50)
CONCRETE, CONCRETE_LO = (150, 144, 136), (118, 112, 108)
PLASTER = (236, 228, 214)
WOOD, WOOD_HI, WOOD_LO, WOOD_DK = (176, 122, 74), (204, 152, 98), (138, 90, 54), (104, 66, 40)
FRAME, FRAME_HI, FRAME_LO = (238, 232, 220), (255, 255, 250), (196, 186, 170)
SNOW, SNOW_LO = (250, 252, 255), (198, 216, 236)
WARM = (1.0, .80, .52)       # lamp light
COOL = (.55, .72, 1.0)       # screens, moonlight

WALL = 5       # thickness of the outer brick walls
SLAB = 5       # floor slab at the bottom of every floor
CEIL = 2


# ---------- time of day, season, moon

def ambient(dark):
    return (.52, .47, .58) if dark else (.98, .97, .95)


def is_winter(date):
    return date.month in (12, 1, 2)


def is_new_year(date):
    return (date.month == 12 and date.day >= 10) or (date.month == 1 and date.day <= 14)


def moon_phase(date):
    """0 = new moon, .5 = full; from the mean synodic month."""
    import datetime
    ref = datetime.date(2000, 1, 6)  # a new moon
    return ((date - ref).days % 29.530588853) / 29.530588853


def moon(cv, cx, cy, r, phase, colour=(244, 238, 206), dim=None):
    """The moon as it really looks on that date."""
    k = math.cos(2 * math.pi * phase)
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y > r * r + r * .6:
                continue
            edge = k * math.sqrt(max(0, r * r - y * y))
            on = x > edge if phase < .5 else x < -edge
            if on:
                cv.px(cx + x, cy + y, colour, 255)
            elif dim is not None:
                cv.px(cx + x, cy + y, dim, 255)


# ---------- the shell of a floor

def bricks(cv, x, y, w, h, base=BRICK, lo=BRICK_LO, hi=BRICK_HI, seed=0):
    rnd = random.Random(seed)
    cv.rect(x, y, w, h, base)
    for r, yy in enumerate(range(y, y + h, 3)):
        cv.rect(x, yy + 2, w, 1, lo)
        for xx in range(x + (0 if r % 2 else 3), x + w, 6):
            cv.rect(xx, yy, 1, 2, lo)
        for xx in range(x, x + w, 6):
            if rnd.random() < .18:
                cv.rect(xx + 1, yy, 3, 1, hi)


def shell(card, ground=0, date=None):
    """Outer brick walls, the ceiling and the slab every floor stands on. Returns the inner box (x, y, w, h).
    ground > 0: this is the ground floor, with that many rows of plinth and street under the slab."""
    cv = card.cv
    w, h = cv.w, cv.h - ground
    for x0 in (0, w - WALL):
        bricks(cv, x0, 0, WALL, h, seed=x0 + h)
        cv.rect(x0, 0, 1, h, INK)
        cv.rect(x0 + WALL - 1, 0, 1, h, INK)
    cv.rect(WALL, 0, w - 2 * WALL, CEIL, PLASTER)
    cv.rect(WALL, CEIL - 1, w - 2 * WALL, 1, lit(PLASTER, -.22))
    y = h - SLAB
    cv.rect(0, y, w, SLAB, CONCRETE)
    cv.rect(0, y, w, 1, INK)
    cv.rect(0, h - 1, w, 1, INK)
    rnd = random.Random(h)
    for _ in range(w // 3):
        cv.px(rnd.randrange(1, w - 1), rnd.randrange(y + 1, h - 1), CONCRETE_LO)
    if ground:
        plinth = ground - 4
        cv.rect(0, h, w, plinth, (112, 106, 104))
        cv.rect(0, h, 1, plinth, INK)
        cv.rect(w - 1, h, 1, plinth, INK)
        for xx in range(6, w, 14):
            cv.rect(xx, h, 1, plinth, (84, 80, 80))
        cv.rect(1, h, w - 2, 1, (140, 134, 130))
        street(cv, 0, h + plinth, w, 4, date, dark=card.dark)
    return WALL, CEIL, w - 2 * WALL, h - SLAB - CEIL


def street(cv, x, y, w, h, date, bumps=True, dark=False):
    """A strip of ground: snow in winter, grass otherwise."""
    winter = date is not None and is_winter(date)
    top, low = (SNOW, SNOW_LO) if winter else ((112, 170, 96), (78, 132, 74))
    g = 0
    if dark and winter:   # snow under the moon
        top, low, g = (176, 190, 226), (130, 146, 190), 255
    rnd = random.Random(w + y)
    cv.rect(x, y, w, h, top, g)
    cv.rect(x, y + h - 1, w, 1, low, g)
    for xx in range(x, x + w):
        if rnd.random() < .12:
            cv.px(xx, y + rnd.randrange(1, max(2, h - 1)), low, g)
    if bumps:
        xx = x + rnd.randrange(2, 12)
        while xx < x + w - 8:
            bw = rnd.randrange(5, 14)
            cv.rect(xx, y - 1, bw, 1, top, g)
            if bw > 8:
                cv.rect(xx + 2, y - 2, bw - 5, 1, top, g)
            xx += bw + rnd.randrange(6, 30)


def stripes(cv, x, y, w, h, base, band, period=8, width=3):
    cv.rect(x, y, w, h, base)
    for xx in range(x + 2, x + w, period):
        cv.rect(xx, y, min(width, x + w - xx), h, band)


def dots(cv, x, y, w, h, base, dot, step=8, shape="diamond"):
    cv.rect(x, y, w, h, base)
    for r, yy in enumerate(range(y + 3, y + h - 2, step // 2 + 1)):
        for xx in range(x + 3 + (r % 2) * (step // 2), x + w - 2, step):
            cv.px(xx, yy, dot)
            if shape == "diamond":
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    cv.px(xx + dx, yy + dy, mix(base, dot, .55))


def planks(cv, x, y, w, h, base=WOOD, board=4, seed=3):
    rnd = random.Random(seed)
    cv.rect(x, y, w, h, base)
    for r, yy in enumerate(range(y, y + h, board)):
        tone = lit(base, rnd.choice((-.06, 0, 0, .05)))
        cv.rect(x, yy, w, board, tone)
        cv.rect(x, yy + board - 1, w, 1, lit(base, -.24))
        for xx in range(x + rnd.randrange(8, 40), x + w, rnd.randrange(34, 58)):
            cv.rect(xx, yy, 1, board - 1, lit(base, -.24))
    cv.rect(x, y, w, 1, lit(base, -.34))


def tiles(cv, x, y, w, h, a, b, size=6):
    cv.rect(x, y, w, h, a)
    for r, yy in enumerate(range(y, y + h, size // 2)):
        for cidx, xx in enumerate(range(x, x + w, size)):
            if (r + cidx) % 2:
                cv.rect(xx, yy, min(size, x + w - xx), min(size // 2, y + h - yy), b)
    cv.rect(x, y, w, 1, lit(a, -.3))


def baseboard(cv, x, y, w, colour=WOOD_LO):
    cv.rect(x, y, w, 3, colour)
    cv.rect(x, y, w, 1, lit(colour, .2))
    cv.rect(x, y + 2, w, 1, lit(colour, -.3))


# ---------- windows

def window(card, x, y, w, h, date, seed=1, curtain=None, sill=True, plant=False):
    """Window on the back wall: the real time of day (page theme), season and moon are outside."""
    cv, dark = card.cv, card.dark
    rnd = random.Random(seed)
    cv.box(x - 2, y - 2, w + 4, h + 4, FRAME, INK, FRAME_HI, FRAME_LO)
    bands = ((18, 24, 54), (24, 33, 70), (32, 44, 88), (44, 58, 106)) if dark else \
        ((126, 186, 232), (148, 200, 238), (172, 214, 243), (196, 228, 247))
    for i, col in enumerate(bands):
        cv.rect(x, y + i * h // 4, w, h - i * h // 4, col, 255)
    if dark:
        for _ in range(max(3, w * h // 90)):
            sx, sy = x + rnd.randrange(1, w - 1), y + rnd.randrange(1, h * 2 // 3)
            cv.px(sx, sy, (250, 244, 214), 255)
            if rnd.random() < .5:
                card.blink(srect(sx * S, sy * S, S, S, bands[0]), rnd.uniform(2.5, 5), rnd.uniform(0, 4), .8, layer=card.mid)
        moon(cv, x + w - 8, y + 7, 4, moon_phase(date), dim=(38, 50, 92))
    else:
        cv.ellipse(x + w - 8, y + 7, 3, 3, (255, 244, 176), 255)
    # the town across the street
    roofs, rx = [], x
    while rx < x + w:
        bw = rnd.randrange(7, 14)
        roofs.append((rx, min(bw, x + w - rx), rnd.randrange(h // 5, h // 2)))
        rx += bw
    for rx, bw, bh in roofs:
        col = (14, 18, 40) if dark else (150, 178, 208)
        cv.rect(rx, y + h - bh, bw, bh, col, 255)
        if is_winter(date):
            cv.rect(rx, y + h - bh, bw, 1, (70, 86, 130) if dark else SNOW, 255)
        for wy in range(y + h - bh + 3, y + h - 1, 4):
            for wx in range(rx + 2, rx + bw - 2, 3):
                if rnd.random() < (.45 if dark else .0):
                    cv.px(wx, wy, (240, 196, 104), 255)
                elif not dark:
                    cv.px(wx, wy, (120, 150, 186), 255)
    if is_winter(date):
        for xx in range(x, x + w):  # snow lying on the outer sill
            cv.rect(xx, y + h - 1 - (rnd.random() < .4), 1, 2, SNOW if not dark else (188, 202, 232), 255)
        card.snow(x * S, y * S, w * S, h * S, max(4, w * h // 110), (226, 234, 250) if dark else (255, 255, 255),
                  seed=seed, layer=card.mid)
    # sashes
    cv.rect(x + w // 2 - 1, y, 2, h, FRAME)
    cv.rect(x + w // 2 - 1, y, 1, h, FRAME_HI)
    cv.rect(x, y + h // 3, w, 2, FRAME)
    cv.rect(x, y + h // 3, w, 1, FRAME_HI)
    if sill:
        cv.box(x - 4, y + h + 2, w + 8, 3, FRAME, INK, FRAME_HI, FRAME_LO)
        cv.shade(x - 3, y + h + 5, w + 6, 2, .8)
    if curtain:
        rod_y = y - 6
        cv.rect(x - 9, rod_y, w + 18, 1, INK)
        cv.rect(x - 9, rod_y + 1, w + 18, 1, WOOD_DK)
        for cx0 in (x - 8, x + w + 1):
            for k in range(7):
                tone = lit(curtain, (-.18, .0, .12, .0, -.12, .06, -.2)[k])
                cv.rect(cx0 + k, rod_y + 2, 1, h + 10, tone)
            cv.rect(cx0 - 1, rod_y + 2, 1, h + 10, INK)
            cv.rect(cx0 + 7, rod_y + 2, 1, h + 10, INK)
            cv.rect(cx0 - 1, rod_y + h + 12, 9, 1, INK)
            cv.rect(cx0, rod_y + 2 + (h + 10) * 2 // 3, 7, 2, lit(curtain, -.4))
    if plant:
        pot_plant(cv, x + 6, y + h + 2)
    if not dark:
        card.light(x + w // 2, y + h, max(w, h) * 2.2, (1.0, .96, .82), .10)


def pot_plant(cv, x, base, leaf=(74, 150, 96), pot=(190, 104, 72)):
    """Small plant with its pot standing on row `base`, x = centre."""
    art = ("....g....",
           "..g.G.g..",
           ".gG.G.Gg.",
           "..GgGgG..",
           "g..GGG..g",
           ".Gg.G.gG.",
           "..GGGGG..",
           ".#######.",
           ".#hpppd#.",
           "..#ppd#..",
           "..#ppd#..",
           "..#####..")
    cv.art(art, {"g": lit(leaf, .28), "G": leaf, "#": INK, "p": pot, "h": lit(pot, .3), "d": lit(pot, -.25)},
           x - 4, base - len(art))


def radiator(cv, x, y, n=6, colour=(232, 224, 208)):
    """Cast-iron battery, the heart of a warm flat. (x, y) is its top-left corner; 14 px tall."""
    cv.rect(x - 3, y + 2, n * 4 + 6, 1, lit(colour, -.35))
    cv.rect(x - 3, y + 11, n * 4 + 6, 1, lit(colour, -.35))
    for i in range(n):
        xx = x + i * 4
        cv.rect(xx, y, 3, 14, INK)
        cv.rect(xx, y + 1, 3, 12, colour)
        cv.rect(xx + 2, y + 1, 1, 12, lit(colour, -.22))
        cv.px(xx, y + 1, lit(colour, .5))
    cv.rect(x, y + 14, 1, 2, INK)
    cv.rect(x + n * 4 - 2, y + 14, 1, 2, INK)


def riser(cv, x, y, h, colour=(226, 218, 204)):
    """The heating pipe that runs through all the flats, one above another."""
    cv.rect(x, y, 3, h, INK)
    cv.rect(x, y, 2, h, colour)
    cv.rect(x + 1, y, 1, h, lit(colour, -.22))
    for yy in (y + 6, y + h - 8):
        cv.rect(x - 1, yy, 4, 2, lit(colour, -.4))
    cv.shade(x + 3, y, 1, h, .85)


# ---------- lamps

def ceiling_lamp(card, x, drop=10, shade=(226, 120, 70), power=.95, radius=120):
    """Cloth lampshade on a cord; lit when it is dark outside."""
    cv = card.cv
    cv.rect(x, CEIL, 1, drop, INK)
    y = CEIL + drop
    on = card.dark
    col = lit(shade, .25) if on else shade
    for i in range(6):
        half = 3 + i
        cv.rect(x - half, y + i, half * 2 + 1, 1, col if i else lit(col, -.2), 255 if on else 0)
        cv.px(x - half - 1, y + i, INK)
        cv.px(x + half + 1, y + i, INK)
    cv.rect(x - 3, y - 1, 7, 1, INK)
    cv.rect(x - 9, y + 6, 19, 1, INK)
    for xx in range(x - 8, x + 9, 2):
        cv.px(xx, y + 6, lit(col, -.3), 255 if on else 0)
    if on:
        cv.rect(x - 2, y + 7, 5, 1, (255, 244, 200), 255)
        card.light(x, y + 10, radius, WARM, power)
    return y + 7


def floor_lamp(card, x, base, height=58, shade=(232, 200, 130), power=.9, radius=100):
    cv = card.cv
    on = card.dark
    top = base - height
    cv.rect(x - 4, base - 2, 9, 2, INK)
    cv.rect(x - 3, base - 2, 7, 1, (120, 112, 104))
    cv.rect(x, top + 10, 1, height - 12, INK)
    col = lit(shade, .3) if on else shade
    for i in range(10):
        half = 4 + i * 4 // 9
        cv.rect(x - half, top + i, half * 2 + 1, 1, col, 255 if on else 0)
        cv.px(x - half - 1, top + i, INK)
        cv.px(x + half + 1, top + i, INK)
    cv.rect(x - 4, top - 1, 9, 1, INK)
    cv.rect(x - 9, top + 10, 19, 1, INK)
    if on:
        card.light(x, top + 14, radius, WARM, power)


def garland(card, x0, x1, y, sag=5, seed=5, n=None, cv=None):
    """String of coloured bulbs, blinking in turns."""
    layer = card.mid if cv in (None, card.cv) else card.over
    cv = cv or card.cv
    rnd = random.Random(seed)
    n = n or max(4, (x1 - x0) // 9)
    cols = ((240, 90, 80), (250, 200, 80), (110, 200, 120), (100, 160, 240), (220, 120, 220))
    pts = []
    for i in range(x1 - x0 + 1):
        t = i / max(1, x1 - x0)
        yy = y + round(sag * math.sin(math.pi * t))
        cv.px(x0 + i, yy, (60, 70, 60))
        pts.append((x0 + i, yy))
    for k in range(n):
        px_, py_ = pts[round((k + .5) * len(pts) / n)]
        col = cols[k % len(cols)]
        cv.rect(px_, py_ + 1, 1, 2, mix(col, (40, 40, 40), .45))
        card.blink(srect(px_ * S - 1, (py_ + 1) * S - 1, S + 2, S * 2 + 2, col, ' fill-opacity=".35"')
                   + srect(px_ * S, (py_ + 1) * S, S, S * 2, lit(col, .25)),
                   rnd.choice((1.6, 2.0, 2.4)), k * .37 % 2, .55, layer=layer)
        if card.dark:
            card.light(px_, py_ + 2, 16, tuple(c / 255 for c in col), .16)


# ---------- furniture

def table(cv, x, y, w, h, top=WOOD, leg=WOOD_LO, thick=3):
    """Table with its top at row y, standing h tall."""
    cv.rect(x + 2, y + thick, 3, h - thick, INK)
    cv.rect(x + 3, y + thick, 1, h - thick, leg)
    cv.rect(x + w - 5, y + thick, 3, h - thick, INK)
    cv.rect(x + w - 4, y + thick, 1, h - thick, leg)
    cv.box(x, y, w, thick, top, INK, lit(top, .22))


def picture(cv, x, y, w, h, inner, frame=WOOD_LO):
    cv.box(x, y, w, h, frame, INK, lit(frame, .25), lit(frame, -.25))
    cv.rect(x + 2, y + 2, w - 4, h - 4, inner)
    cv.shade(x + 1, y + h, w, 1, .8)


def mug(card, x, base, colour=(200, 80, 70), steam=True):
    cv = card.cv
    cv.box(x, base - 5, 5, 5, colour, INK, lit(colour, .3))
    cv.px(x + 5, base - 4, INK)
    cv.px(x + 6, base - 3, INK)
    cv.px(x + 5, base - 2, INK)
    if steam:
        for i in range(2):
            card.rise(srect((x + 1 + i * 2) * S, (base - 8) * S, S, S, "#ffffff") +
                      srect((x + 2 + i * 2) * S, (base - 9) * S, S, S, "#ffffff"), -3, -15, 3.2, i * 1.6, 6, .5)


def books_row(cv, x, base, colours, seed=2, heights=(7, 9)):
    """Books standing on a shelf; returns the x after the last one."""
    rnd = random.Random(seed)
    for col in colours:
        w, h = rnd.choice((2, 2, 3)), rnd.randrange(*heights)
        cv.rect(x, base - h, w, h, col)
        cv.rect(x, base - h, 1, h, lit(col, .25))
        cv.px(x + w - 1, base - h + 2, lit(col, .5))
        cv.rect(x + w, base - h, 1, h, INK)
        x += w + 1
    return x


def shelf(cv, x, y, w, colour=WOOD):
    cv.box(x, y, w, 3, colour, INK, lit(colour, .2))
    cv.rect(x + 2, y + 3, 1, 3, INK)
    cv.rect(x + w - 3, y + 3, 1, 3, INK)
    cv.shade(x + 1, y + 3, w - 2, 2, .8)


def rug(cv, cx, cy, rx, ry, a, b):
    cv.ellipse(cx, cy, rx, ry, INK)
    cv.ellipse(cx, cy, rx - 1, ry - 1, a)
    cv.ellipse(cx, cy, rx - 4, max(1, ry - 2), b)
    cv.ellipse(cx, cy, rx - 8, max(1, ry - 4), a)


def text_px(c):
    return hexc(c)


def fir(card, x, base, height=40, cv=None):
    """New Year tree with blinking lights and presents; x = trunk, standing on row `base`."""
    cv = cv or card.cv
    rnd = random.Random(x * 7 + base)
    green, hi, lo = (44, 120, 78), (78, 160, 104), (28, 84, 62)
    cv.shade_ellipse(x, base, 14, 3, .7)
    cv.rect(x - 1, base - 5, 3, 5, WOOD_DK)
    top = base - height
    tiers = 4
    th = (height - 6) // tiers
    for t in range(tiers):
        for i in range(th + 2):
            yy = top + 3 + t * th + i
            half = 2 + t * 2 + i * (5 + t) // (th + 1)
            cv.rect(x - half, yy, half * 2 + 1, 1, green)
            cv.rect(x - half, yy, max(1, half // 2), 1, hi)
            cv.rect(x + half - max(1, half // 3) + 1, yy, max(1, half // 3), 1, lo)
            cv.px(x - half - 1, yy, INK)
            cv.px(x + half + 1, yy, INK)
            if i == th + 1:
                cv.rect(x - half, yy + 1, half * 2 + 1, 1, INK)
    cv.art((".y.", "yYy", ".y."), {"y": (255, 214, 90), "Y": (255, 244, 190)}, x - 1, top, glow=255)
    cols = ((240, 90, 80), (250, 200, 80), (120, 190, 255), (230, 130, 230))
    for k in range(11):
        t = rnd.uniform(.15, 1)
        yy = top + 4 + round(t * (height - 12))
        half = max(1, round((2 + t * (tiers * 2 + 5)) * .8))
        xx = x + rnd.randrange(-half, half + 1)
        col = cols[k % len(cols)]
        cv.px(xx, yy, mix(col, (30, 30, 30), .4))
        card.blink(srect(xx * S - 1, yy * S - 1, S + 2, S + 2, col, ' fill-opacity=".4"') + srect(xx * S, yy * S, S, S, lit(col, .3)),
                   rnd.choice((1.4, 1.8, 2.2)), rnd.uniform(0, 2), .5, layer=card.mid if cv is card.cv else card.over)
    for px_, w_, h_, col, rib in ((x - 13, 7, 5, (220, 80, 80), (255, 230, 120)), (x + 6, 6, 6, (90, 140, 220), (250, 250, 250))):
        cv.box(px_, base - h_, w_, h_, col, INK, lit(col, .25))
        cv.rect(px_ + w_ // 2, base - h_ + 1, 1, h_ - 2, rib)
        cv.px(px_ + w_ // 2 - 1, base - h_ - 1, rib)
        cv.px(px_ + w_ // 2 + 1, base - h_ - 1, rib)
    if card.dark:
        card.light(x, base - height // 2, 34, (1.0, .85, .6), .35)
