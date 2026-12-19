"""What is seen from the street: the roof with the attic cut open, and the kiosks in front of the house."""
import math
import random

import parts as P
from kit import FS, S, Card, hexc, logo, rect, text
from parts import INK, WOOD, WOOD_DK, WOOD_HI, WOOD_LO
from pix import lit, mix

LW = 279
SLOPE = .16       # how much the mansard leans in per row
ROOF = 10         # thickness of the roof slope
TOPZ = 33         # head room over the shelves: the sign and whoever is up there
TILE, CELL, PITCH = 15, 17, 18


def attic_layout(n, in_top):
    """Rows of boxes that fit under the leaning roof: (floor row, [(y, x of the first box, count)])."""
    for rows in range(1, 14):
        in_bot = in_top + TOPZ + rows * PITCH
        out, left = [], n
        caps = []
        for r in range(rows):
            y = in_top + TOPZ + r * PITCH
            xin = math.ceil(12 + SLOPE * (in_bot - y)) + 2
            caps.append((y, (LW - 2 * xin + 2) // CELL))
        if sum(c for _, c in caps) < n:
            continue
        spare = sum(c for _, c in caps) - n
        for i, (y, cap) in enumerate(caps):  # the top rows give up the spare places
            give = min(spare, cap - 1) if i == 0 else 0
            spare -= give
            cnt = min(left, cap - give)
            out.append((y, (LW - cnt * CELL + (CELL - TILE)) // 2, cnt))
            left -= cnt
        return in_bot, out
    raise ValueError("the attic is not that big")


def roof(stack, date, dark, name="DverkaSK"):
    """stack: [(name, logo file)]. The roof with the sign, and the attic where the pre-2026 stack is kept in boxes."""
    sky = 38
    deck_y, in_top = sky, sky + 4
    in_bot, rows = attic_layout(len(stack), in_top)
    H = in_bot + P.SLAB
    card = Card(LW, H, f"{name}: my stack before 2026", dark)
    cv = card.cv
    card.ambient = P.ambient(dark)
    winter = P.is_winter(date)
    xl = lambda y: 12 + SLOPE * (in_bot - y)          # inner edge of the left slope
    xo = lambda y: xl(y) - ROOF                        # outer edge

    # ---- inside: boards, rafters
    back = (126, 88, 62)
    cv.rect(0, in_top, LW, in_bot - in_top, back)
    for yy in range(in_top, in_bot, 6):
        cv.rect(0, yy + 5, LW, 1, lit(back, -.2))
    for xx in range(20, LW, 42):
        cv.rect(xx, in_top, 4, in_bot - in_top, lit(back, -.28))
        cv.rect(xx, in_top, 1, in_bot - in_top, lit(back, -.1))
    # shelves and the boxes on them
    rnd = random.Random(26)
    top_board = in_top + TOPZ - 2
    span = lambda y: (math.ceil(xl(y)) + 1, LW - 2 * (math.ceil(xl(y)) + 1))
    bx0, bw0 = span(top_board)
    cv.box(bx0, top_board, bw0, 2, WOOD, None, WOOD_HI)
    cv.shade(bx0, top_board + 2, bw0, 2, .75)
    i = 0
    for y, x_first, cnt in rows:
        sx0, sw0 = span(y + TILE)
        cv.box(sx0, y + TILE, sw0, 2, WOOD, None, WOOD_HI)
        cv.rect(sx0, y + TILE + 2, sw0, 1, lit(back, -.4))
        for k in range(cnt):
            nm, file = stack[i]
            i += 1
            x = x_first + k * CELL
            box = lit((204, 164, 112), rnd.choice((-.08, 0, 0, .06)))
            cv.rect(x, y, TILE, TILE, box)
            cv.rect(x, y + TILE - 1, TILE, 1, lit(box, -.3))
            cv.rect(x + TILE - 1, y, 1, TILE, lit(box, -.2))
            cv.rect(x + 1, y + 1, TILE - 2, TILE - 3, (246, 240, 226), 130)
            if rnd.random() < .3:
                cv.rect(x + 5, y, 5, 1, (232, 214, 170))
            card.over.append(logo(file, x * S + 5, y * S + 4, 35))
    # the sign on chains
    pw = 114
    px0, py0 = (LW - pw) // 2, in_top + 9
    for cx_ in (px0 + 8, px0 + pw - 9):
        for yy in range(in_top, py0, 2):
            cv.px(cx_, yy, (60, 50, 46))
    cv.shade(px0 + 1, py0 + 1, pw, 12, .8)
    cv.box(px0, py0, pw, 12, (222, 182, 124), INK, (240, 206, 150), (180, 138, 90), glow=150)
    card.over.append(text(LW * S // 2, py0 * S + 27, "MY STACK BEFORE 2026", "#3c2618", anchor="middle"))
    # bare bulbs
    for bxx in (px0 - 30, px0 + pw + 30):
        cv.rect(bxx, in_top, 1, 6, INK)
        cv.rect(bxx - 1, in_top + 6, 3, 2, (90, 84, 80))
        cv.rect(bxx - 1, in_top + 8, 3, 3, (255, 236, 160) if dark else (236, 232, 220), 255 if dark else 0)
        if dark:
            card.light(bxx, in_top + 14, 120, P.WARM, .8, sy=1.25)
    if dark:
        card.light(LW // 2, in_bot - 30, 150, P.WARM, .3, sx=1.6)
    # cobwebs in the corners, dust in the lamp light
    web = (214, 208, 200)
    for side in (0, 1):
        ex = math.ceil(xl(in_top)) + 1 if side == 0 else LW - math.ceil(xl(in_top)) - 2
        d = 1 if side == 0 else -1
        for k in range(9):
            cv.px(ex + d * k, in_top + 8 - k, web)
            cv.px(ex + d * k, in_top + (k * k) // 9, web)
            if k % 3 == 0:
                cv.px(ex + d * (k + 1), in_top + 3, web)
    for k in range(7):
        dx, dy = rnd.randrange(40, LW - 40), rnd.randrange(in_top + 6, in_top + TOPZ - 6)
        card.rise(rect(dx * S, dy * S, 2, 2, "#fff3d0"), rnd.choice((-18, 14, 22)), -rnd.randrange(14, 30), rnd.uniform(6, 10),
                  rnd.uniform(0, 8), 30, .55)
    edge = math.ceil(xl(top_board - 20))
    card.kolobok("search", (edge + px0) // 2 + 2, top_board)
    card.kolobok("sclerosis", LW - (edge + px0) // 2 - 2, top_board)

    # ---- cut everything to the roof's outline, then put the slopes on
    cv.clip_poly([(xl(in_top), in_top), (LW - 1 - xl(in_top), in_top), (LW - 1 - xl(in_bot), in_bot), (xl(in_bot), in_bot)])
    slate, slate_hi, slate_lo = (104, 112, 138), (132, 142, 168), (74, 80, 104)
    for y in range(in_top - 1, in_bot):
        a, b = round(xo(y)), math.ceil(xl(y))
        row = (y - in_top) % 4
        for x0, x1 in ((a, b), (LW - 1 - b, LW - 1 - a)):
            cv.rect(x0, y, x1 - x0 + 1, 1, slate_lo if row == 3 else slate)
            if row == 0:
                cv.rect(x0 + 1, y, x1 - x0 - 1, 1, slate_hi)
            if row != 3:
                cv.px(x0 + 2 + (((y - in_top) // 4) % 2) * 3, y, slate_lo)
                cv.px(x0 + 7 + (((y - in_top) // 4) % 2) * 3 - 3, y, slate_lo)
            cv.px(x0, y, INK)
            cv.px(x1, y, INK)
            if winter and row == 0 and (y // 4) % 3 == 0:
                edge = x0 if x0 < LW // 2 else x1
                cv.rect(edge - (0 if x0 < LW // 2 else 2), y - 1, 3, 1, P.SNOW if not dark else (176, 190, 226), 0 if not dark else 255)
    # the flat top
    dx0 = round(xo(in_top)) - 2
    cv.box(dx0, deck_y, LW - 2 * dx0, 4, slate_lo, INK, slate)
    snow_c, sg = (P.SNOW, 0) if not dark else ((176, 190, 226), 255)
    if winter:
        rnd2 = random.Random(3)
        for xx in range(dx0, LW - dx0):
            hgt = 3 + (rnd2.random() < .35)
            cv.rect(xx, deck_y - hgt + 1, 1, hgt, snow_c, sg)
        cv.rect(dx0 - 1, deck_y, 1, 1, snow_c, sg)
        cv.rect(LW - dx0, deck_y, 1, 1, snow_c, sg)
    roof_y = deck_y - (3 if winter else 0)
    # the slab under the attic
    y = in_bot
    cv.rect(0, y, LW, P.SLAB, P.CONCRETE)
    cv.rect(0, y, LW, 1, INK)
    cv.rect(0, H - 1, LW, 1, INK)
    cv.rect(0, y, 1, P.SLAB, INK)
    cv.rect(LW - 1, y, 1, P.SLAB, INK)
    cv.rect(1, y + 1, LW - 2, 1, (176, 170, 162))

    # ---- on the roof
    chx = LW - dx0 - 46                                   # chimney
    P.bricks(cv, chx, deck_y - 22, 13, 22, seed=9)
    cv.rect(chx, deck_y - 22, 1, 22, INK)
    cv.rect(chx + 12, deck_y - 22, 1, 22, INK)
    cv.box(chx - 2, deck_y - 25, 17, 4, P.CONCRETE, INK, (188, 182, 174))
    if winter:
        cv.rect(chx - 1, deck_y - 27, 15, 2, snow_c, sg)
        cv.rect(chx + 2, deck_y - 28, 8, 1, snow_c, sg)
    smoke = "#c9d2e6" if dark else "#b7c3d6"
    for k in range(3):
        px_, py_ = (chx + 3) * S, (deck_y - 36) * S
        puff = (rect(px_ + 3, py_, 15, 3, smoke) + rect(px_, py_ + 3, 24, 9, smoke) + rect(px_ + 6, py_ + 12, 15, 3, smoke)
                + rect(px_ + 18, py_ - 3, 9, 6, smoke))
        card.rise(puff, 42, -72, 7, k * 2.33, 24, .6)
    ax = dx0 + 8                                          # aerial
    cv.rect(ax, 5, 1, deck_y - 5, INK)
    for yy, half in ((7, 5), (11, 3), (15, 5)):
        cv.rect(ax - half, yy, half * 2 + 1, 1, INK)
        cv.px(ax - half, yy - 1, INK)
        cv.px(ax + half, yy - 1, INK)
    # the letters on their scaffold
    size = 48
    tw = len(name) * size
    tx0 = (LW * S - tw) // 2
    base_px = (roof_y - 6) * S
    sx0, sx1 = tx0 // S - 2, (tx0 + tw) // S + 2
    cv.rect(sx0, roof_y - 5, sx1 - sx0, 1, INK)
    cv.rect(sx0, roof_y - 3, sx1 - sx0, 1, INK)
    for xx in range(sx0 + 2, sx1, 9):
        cv.rect(xx, roof_y - 5, 1, 6, INK)
        cv.px(xx + 1, roof_y - 4, INK)
    if dark:
        card.defs.append('<filter id="neon" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="5" result="b"/>'
                         '<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
        letters = []
        for k, ch in enumerate(name):
            el = text(tx0 + k * size, base_px, ch, "#ffe9a8", size)
            if k == len(name) - 3:   # one tube is always about to die
                kk = card.key("fl")
                card.css.append(f".{kk} {{ animation: {kk} 5.5s steps(1) infinite; }} @keyframes {kk} {{ 0%, 100% {{ opacity: 1; }} "
                                "41% { opacity: .25; } 43% { opacity: 1; } 45% { opacity: .2; } 49% { opacity: 1; } 78% { opacity: .5; } 79% { opacity: 1; } }")
                el = f'<g class="{kk}">{el}</g>'
            letters.append(el)
        card.over.append(text(tx0, base_px, name, "#5a4630", size))
        card.over.append(f'<g filter="url(#neon)">{"".join(letters)}</g>')
        card.light(LW // 2, roof_y - 10, 90, (1.0, .85, .55), .5, sx=2.2)
    else:
        card.over.append(text(tx0 + 3, base_px + 3, name, "#6e2a22", size))
        card.over.append(text(tx0, base_px, name, "#e4573f", size))
    card.kolobok("preved", dx0 + 32, roof_y + 1, layer=card.over)
    if P.is_new_year(date):
        card.kolobok("ded_moroz", LW - dx0 - 18, roof_y + 1, layer=card.over)
    else:
        card.kolobok("yahoo", LW - dx0 - 20, roof_y + 1, layer=card.over)

    # ---- the sky is the page itself
    W_, sky_px = LW * S, deck_y * S
    rs = random.Random(12)
    if dark:
        P.moon(cv, 9, 11, 6, P.moon_phase(date), dim=(30, 38, 62))
        for k in range(26):
            sx_, sy_ = rs.randrange(0, LW) * S, rs.randrange(0, sky - 4) * S
            if tx0 - 20 < sx_ < tx0 + tw + 20 and sy_ > 40:
                continue
            star = rect(sx_, sy_, S, S, "#f4ecc8")
            if k % 2:
                card.blink(star, rs.uniform(3, 6), rs.uniform(0, 5), .85, layer=card.mid)
            else:
                card.mid.append(star)
    else:
        cv.ellipse(10, 11, 6, 6, (255, 214, 110), 255)
        for ddx, ddy in ((-9, 0), (9, 0), (0, -9), (0, 9), (-7, -7), (7, -7), (-7, 7), (7, 7)):
            cv.px(10 + ddx, 11 + ddy, (255, 214, 110), 255)
        for k, (cy_, dur) in enumerate(((6, 70), (20, 95))):
            kk = card.key("cl")
            cloud = (rect(0, cy_ * S + 6, 66, 9, "#dfe8f4") + rect(9, cy_ * S, 30, 6, "#dfe8f4") + rect(30, cy_ * S - 6, 21, 6, "#dfe8f4")
                     + rect(3, cy_ * S + 15, 60, 3, "#c9d6e8"))
            card.css.append(f".{kk} {{ animation: {kk} {dur}s steps({dur * 3}) {-k * 40}s infinite; }} @keyframes {kk} {{ "
                            f"from {{ transform: translateX(-80px); }} to {{ transform: translateX({W_ + 20}px); }} }}")
            card.mid.append(f'<g class="{kk}">{cloud}</g>')
    if winter:
        t, b = in_top * S, in_bot * S
        clip = [(0, 0), (W_, 0), (W_, b), ((LW - xo(in_bot)) * S, b), ((LW - xo(in_top)) * S, t), (W_ - dx0 * S, t), (W_ - dx0 * S, (roof_y) * S),
                (dx0 * S, roof_y * S), (dx0 * S, t), (xo(in_top) * S, t), (xo(in_bot) * S, b), (0, b)]
        card.snow(0, 0, W_, b, 46, "#eef3ff" if dark else "#b9cbe4", seed=8, layer=card.mid, clip=[(round(a), round(c)) for a, c in clip])
    return card.svg()


KIOSKS = {
    "spigot": dict(name="SPIGOT", colour=(237, 129, 6), icon="spigot.svg", line="RESOURCES", seller="good"),
    "modrinth": dict(name="MODRINTH", colour=(0, 175, 92), icon="modrinth.svg", line="PROJECTS", seller="yes"),
    "wakatime": dict(name="WAKATIME", colour=(72, 96, 160), icon="wakatime.svg", line="", seller="whistle"),
}


def kiosk(kind, date, dark, line=None):
    """A stall on the street in front of the house; each one is a link."""
    k = KIOSKS[kind]
    line = line or k["line"]
    w, h = 88, 70
    card = Card(w, h, k["name"].title(), dark)
    cv, front = card.cv, card.front
    card.ambient = P.ambient(dark)
    winter = P.is_winter(date)
    col = k["colour"]
    ground = h - 5
    P.street(cv, 0, ground, w, 5, date, dark=dark)
    bx, by, bw = 6, 22, 76
    bh = ground - by
    # inside, seen through the window
    wx, wy, ww, wh = bx + 6, by + 6, 46, 22
    inside = (250, 214, 150) if dark else (120, 92, 76)
    cv.rect(wx, wy, ww, wh + 4, inside, 255 if dark else 0)
    for sy_ in (wy + 7, wy + 15):
        cv.rect(wx, sy_, ww, 1, lit(inside, -.35), 255 if dark else 0)
    rnd = random.Random(sum(map(ord, kind)))
    for sy_ in (wy + 7, wy + 15):
        xx = wx + 2
        while xx < wx + ww - 4:
            gw, gh = rnd.randrange(3, 6), rnd.randrange(3, 6)
            gc = rnd.choice((col, lit(col, .35), (240, 236, 226), (200, 80, 70), (90, 140, 210)))
            cv.rect(xx, sy_ - gh, gw, gh, gc, 200 if dark else 0)
            xx += gw + rnd.randrange(1, 3)
    card.kolobok(k["seller"], wx + ww // 2, wy + wh + 3)
    # the stall itself, with a hole for the window
    wall = (232, 224, 206)
    front.box(bx, by, bw, bh, wall, INK, lit(wall, .4), lit(wall, -.2))
    for xx in range(bx + 4, bx + bw - 2, 4):
        front.rect(xx, by + 1, 1, bh - 2, lit(wall, -.08))
    front.erase(wx, wy, ww, wh)
    for a, b, c, d in ((wx - 1, wy - 1, ww + 2, 1), (wx - 1, wy + wh, ww + 2, 1), (wx - 1, wy, 1, wh), (wx + ww, wy, 1, wh)):
        front.rect(a, b, c, d, INK)
    front.box(wx - 3, wy + wh, ww + 6, 3, WOOD, INK, WOOD_HI)               # counter
    # door
    dxx = bx + bw - 20
    front.box(dxx, by + 10, 15, bh - 10, lit(col, -.25), INK, lit(col, -.05), lit(col, -.45))
    front.box(dxx + 3, by + 13, 9, 9, (22, 30, 62) if dark else (170, 210, 240), INK, glow=255)
    front.rect(dxx + 11, by + 28, 2, 2, (240, 210, 120))
    # awning
    ay = by - 2
    for i, xx in enumerate(range(bx - 3, bx + bw + 3, 4)):
        c = col if i % 2 == 0 else (246, 242, 232)
        front.rect(xx, ay, min(4, bx + bw + 3 - xx), 5, c)
        front.rect(xx, ay + 5, min(4, bx + bw + 3 - xx), 1, lit(c, -.2))
        front.rect(xx + 1, ay + 6, 2, 1, lit(c, -.2))
    front.rect(bx - 4, ay - 1, bw + 8, 1, INK)
    front.rect(bx - 4, ay, 1, 6, INK)
    front.rect(bx + bw + 3, ay, 1, 6, INK)
    # sign on the roof
    sg_w = max(len(k["name"]) * FS + 44, 150) // S + 2
    sgx = (w - sg_w) // 2
    front.rect(sgx + 6, ay - 4, 2, 3, INK)
    front.rect(sgx + sg_w - 8, ay - 4, 2, 3, INK)
    front.box(sgx, ay - 17, sg_w, 13, col, INK, lit(col, .3), lit(col, -.3), glow=140)
    card.over.append(rect(sgx * S + 9, (ay - 17) * S + 7, 26, 26, "#f6f2e8"))
    card.over.append(logo(k["icon"], sgx * S + 12, (ay - 17) * S + 10, 20))
    card.over.append(text(sgx * S + 42, (ay - 17) * S + 29, k["name"], "#ffffff"))
    # what they deal in, painted under the window
    if line:
        card.over.append(text((wx + ww // 2) * S + 1, (wy + wh + 13) * S, line, hexc(lit(col, -.35)), anchor="middle"))
    if winter:
        snow_c, sg = (P.SNOW, 0) if not dark else ((176, 190, 226), 255)
        rnd2 = random.Random(w)
        for xx in range(sgx, sgx + sg_w):
            hgt = 2 + (rnd2.random() < .4)
            front.rect(xx, ay - 17 - hgt, 1, hgt, snow_c, sg)
        for xx in range(bx - 4, bx + bw + 4):
            hgt = 1 + (rnd2.random() < .4)
            front.rect(xx, ay - 1 - hgt, 1, hgt, snow_c, sg)
        card.snow(0, 0, w * S, ground * S, 9, "#eef3ff" if dark else "#b9cbe4", seed=len(kind), layer=card.mid)
    if P.is_new_year(date):
        P.garland(card, bx - 2, bx + bw + 1, ay + 7, 2, seed=len(kind), n=9, cv=front)
    if dark:
        card.light(wx + ww // 2, wy + wh, 60, P.WARM, .85)
    return card.svg()
