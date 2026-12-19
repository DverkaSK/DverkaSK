"""Playlist card as a scene in the kolobok world: a kolobok in headphones sinks into a beanbag in his room
and listens to the playlist on the big CRT on his desk. The monitor is the readable part: the player
with the playing track's cover, a ticking clock, the seek bar and all five tracks, in 16px pixel type.
Night (dark theme): lit by the screen and a floor lamp; day (light theme): sun through the window.

Same building blocks as player_card.py (font, colour skin, recoloured koloboks).
"""
import base64
import io

from PIL import Image

from player_card import (ASSETS, C, FS, LOOP, U, esc, font_face, hx, kolobok_colors, mmss, palette, recolor_kolobok,
                         rect, stepped)

W, H = 838, 480
FLOOR = 372        # wall meets floor
PANEL = 270        # wood panelling below this line
HOLD = 3           # seconds a scrolling line rests on its start
STEP = .2          # seconds per character while scrolling


def t(x, y, s, fill, anchor="start", size=FS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="PS2P" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def box(x, y, w, h, face, hi, lo, ink):
    """Outlined block lit from the top left."""
    return (rect(x, y, w, h, ink) + rect(x + U, y + U, w - 2 * U, h - 2 * U, lo)
            + rect(x + U, y + U, w - 3 * U, h - 3 * U, hi) + rect(x + 2 * U, y + 2 * U, w - 4 * U, h - 4 * U, face))


def blob(cx, cy, rx, ry, fill, extra=""):
    """Pixel ellipse, one 2px row at a time."""
    d = ""
    for y in range(-ry, ry, U):
        yy = (y + U / 2) / ry
        half = round(rx * max(0, 1 - yy * yy) ** .5 / U) * U
        if half:
            d += f"M{cx - half} {cy + y}h{2 * half}v{U}h-{2 * half}z"
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def pixel_cover(art, n):
    """The cover squeezed to n x n pixels with a small palette: reads as pixel art, not a photo."""
    im = Image.open(io.BytesIO(base64.b64decode(art.split(",", 1)[1]))).convert("RGB")
    im = im.resize((n, n), Image.BOX).quantize(32, dither=Image.Dither.NONE).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def img(href, x, y, w, h):
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" style="image-rendering:pixelated" href="{href}"/>'


def pixels(art, x, y, fill, u=U):
    d = "".join(f"M{x + c * u} {y + r * u}h{u}v{u}h-{u}z" for r, row in enumerate(art) for c, ch in enumerate(row) if ch == "#")
    return f'<path d="{d}" fill="{fill}"/>'


NOTE1 = ("..##",
         "..#.",
         "..#.",
         "..#.",
         "###.",
         "###.")
NOTE2 = ("..#####",
         "..#...#",
         "..#...#",
         "..#...#",
         "###.###",
         "###.###")


def roll_time(label):
    return len(label + "  *  ") * STEP


def marquee(key, x, y, w, label, fill, css, defs, size=FS, window=None):
    """One line of `size` text with its top at y; scrolls a character per step when it does not fit.
    window=(start, cycle): roll only from `start` s into a shared `cycle`, resting on the start otherwise,
    so several lines can take turns instead of all moving at once."""
    w = w // size * size  # whole characters only, never a sliced glyph at the edge
    defs.append(f'<clipPath id="clip-{key}"><rect x="{x}" y="{y - 2}" width="{w}" height="{size + 4}"/></clipPath>')
    if len(label) * size <= w:
        return t(x, y + size, label, fill, size=size)
    line = label + "  *  "
    span = len(line) * size
    # rests on the start for HOLD seconds so the beginning is readable, then rolls one character per step
    roll = len(line) * STEP
    start, cycle = window or (HOLD, HOLD + roll)
    a, b = 100 * start / cycle, 100 * (start + roll) / cycle
    css.append(f".mq-{key} {{ animation: mq-{key} {cycle:.2f}s infinite; }}"
               f" @keyframes mq-{key} {{ 0%, {a:.2f}% {{ transform: translateX(0); animation-timing-function: steps({len(line)}); }}"
               f" {b:.2f}%, 100% {{ transform: translateX(-{span}px); }} }}")
    run = "".join(t(x + k * span, y + size, line, fill, size=size) for k in range(-(-w // span) + 1))
    return f'<g clip-path="url(#clip-{key})"><g class="mq-{key}">{run}</g></g>'


def colours(a, p, dark):
    """Room materials. Hues: wallpaper and beanbag from the accent, rug from the partner, wood stays wood."""
    wood = 26 / 360
    if dark:
        return dict(
            ink="#0b0a0d", wall=hx(a, .18, .17), wall_dot=hx(a, .18, .21),
            panel=hx(wood, .28, .17), panel_hi=hx(wood, .28, .23), panel_lo=hx(wood, .28, .11),
            floor=hx(wood, .3, .2), floor2=hx(wood, .3, .175), seam=hx(wood, .3, .12),
            desk=hx(wood, .34, .27), desk_hi=hx(wood, .34, .36), desk_lo=hx(wood, .34, .17),
            plastic=hx(.12, .12, .62), plastic_hi=hx(.12, .12, .74), plastic_lo=hx(.12, .12, .44),
            frame=hx(wood, .25, .32), frame_hi=hx(wood, .25, .42), frame_lo=hx(wood, .25, .2),
            curtain=hx(a, .38, .34), curtain_hi=hx(a, .38, .42), curtain_lo=hx(a, .38, .24),
            bag=hx(a, .42, .4), bag_hi=hx(a, .42, .5), bag_lo=hx(a, .42, .28),
            rug=hx(p, .28, .25), rug2=hx(p, .28, .3), metal=hx(.6, .05, .3), shade="#ffe2a0",
            sky=("#121834", "#16203f", "#1b284b", "#213058"))
    return dict(
        ink="#2b211b", wall=hx(a, .32, .84), wall_dot=hx(a, .32, .78),
        panel=hx(wood, .36, .55), panel_hi=hx(wood, .36, .63), panel_lo=hx(wood, .36, .44),
        floor=hx(wood, .4, .6), floor2=hx(wood, .4, .56), seam=hx(wood, .4, .46),
        desk=hx(wood, .42, .5), desk_hi=hx(wood, .42, .6), desk_lo=hx(wood, .42, .38),
        plastic=hx(.12, .16, .8), plastic_hi=hx(.12, .16, .9), plastic_lo=hx(.12, .16, .64),
        frame=hx(wood, .15, .94), frame_hi="#ffffff", frame_lo=hx(wood, .15, .78),
        curtain=hx(a, .42, .7), curtain_hi=hx(a, .42, .78), curtain_lo=hx(a, .42, .6),
        bag=hx(a, .45, .58), bag_hi=hx(a, .45, .68), bag_lo=hx(a, .45, .46),
        rug=hx(p, .32, .66), rug2=hx(p, .32, .72), metal=hx(.6, .05, .35), shade=hx(a, .3, .74),
        sky=("#86bfe9", "#96c9ee", "#a7d3f2", "#b9dcf5"))


def window(x, y, w, h, dark, css):
    """Sash window: night sky with twinkling stars and a moon, or day sky with a drifting cloud."""
    out = box(x - 10, y - 10, w + 20, h + 20, C["frame"], C["frame_hi"], C["frame_lo"], C["ink"])
    out += f'<clipPath id="sky"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#sky)">'
    for i, col in enumerate(C["sky"]):
        out += rect(x, y + i * h // 4, w, h - i * h // 4, col)
    if dark:
        for i, (sx, sy) in enumerate(((.12, .1), (.62, .08), (.38, .26), (.86, .4), (.2, .55), (.55, .62), (.8, .8), (.1, .85))):
            css.append(f".st{i} {{ animation: tw 3.2s steps(1) {i * .41:.2f}s infinite; }}")
            out += f'<g class="st{i}">{rect(x + round(w * sx / U) * U, y + round(h * sy / U) * U, U, U, "#fff4cf")}</g>'
        css.append("@keyframes tw { 0% { opacity: 1; } 60% { opacity: .2; } }")
        out += blob(x + w - 40, y + 34, 14, 14, "#f4edc9") + blob(x + w - 32, y + 30, 12, 12, C["sky"][0])
        # rooftops of the kolobok town with a few lit windows
        roofs = [(0, 40), (34, 56), (70, 34), (96, 50), (128, 42)]
        for i, (rx, rh) in enumerate(roofs):
            bw = (roofs[i + 1][0] if i + 1 < len(roofs) else w) - rx
            out += rect(x + rx, y + h - rh, bw, rh, "#0d1126")
            for k in range(2):
                if (i + k) % 2 == 0:
                    out += rect(x + rx + 8 + k * 12, y + h - rh + 10, 6, 6, "#e9c46a")
    else:
        out += blob(x + w - 36, y + 30, 14, 14, "#fff3b8")
        cloud = blob(24, 12, 24, 8, "#ffffff") + blob(16, 6, 12, 8, "#ffffff") + blob(32, 4, 10, 8, "#ffffff")
        css.append(f".cl {{ animation: cl 36s steps(72) infinite; }} @keyframes cl {{ from {{ transform: translate({x - 56}px, {y + 40}px); }}"
                   f" to {{ transform: translate({x + w + 8}px, {y + 40}px); }} }}")
        out += f'<g class="cl">{cloud}</g>'
        roofs = [(0, 34), (40, 48), (80, 30), (110, 44)]
        for i, (rx, rh) in enumerate(roofs):
            bw = (roofs[i + 1][0] if i + 1 < len(roofs) else w) - rx
            out += rect(x + rx, y + h - rh, bw, rh, "#9bb6cf")
    out += "</g>"
    out += rect(x + w // 2 - 3, y, 6, h, C["frame"]) + rect(x, y + h // 2 - 3, w, 6, C["frame"])
    out += rect(x + w // 2 - 3, y, U, h, C["frame_hi"]) + rect(x, y + h // 2 - 3, w, U, C["frame_hi"])
    # sill
    out += box(x - 18, y + h + 8, w + 36, 12, C["frame"], C["frame_hi"], C["frame_lo"], C["ink"])
    # curtains gathered at the sides, a rod on top
    for cx, flip in ((x - 34, 1), (x + w + 10, -1)):
        out += rect(cx, y - 22, 24, h + 64, C["ink"]) + rect(cx + U, y - 22, 20, h + 62, C["curtain"])
        for k in range(3):
            out += rect(cx + 4 + k * 7, y - 22, 3, h + 62, C["curtain_hi"] if k % 2 == 0 else C["curtain_lo"])
        out += rect(cx - 2, y + h // 2 + 10, 28, 6, C["frame_lo"])  # tie-back
        _ = flip
    out += rect(x - 42, y - 28, w + 84, 6, C["ink"]) + rect(x - 40, y - 26, w + 80, U, C["metal"])
    return out


def card_svg(tracks, playlist, dark=True):
    C.clear()
    C.update(palette(tracks))
    a, p = C["hue_a"], C["hue_p"]
    C.update(colours(a, p, dark))
    now = tracks[0]
    dur = now["durationMs"] / 1000
    start = round(min(67, dur * .3))
    artist = lambda tr: ", ".join(x["name"] for x in tr["artists"])
    parts, css, defs = [], [], []

    # ---- room shell: wallpaper with a small diamond print, wood panelling, skirting, plank floor
    parts.append(rect(0, 0, W, PANEL, C["wall"]))
    for row, y in enumerate(range(14, PANEL - 8, 28)):
        for x in range(14 + (row % 2) * 18, W, 36):
            parts.append(pixels((".#.", "###", ".#."), x, y, C["wall_dot"]))
    parts.append(rect(0, PANEL, W, FLOOR - PANEL, C["panel"]))
    for x in range(10, W, 92):  # raised panels
        parts.append(rect(x, PANEL + 18, 76, FLOOR - PANEL - 34, C["panel_lo"]) + rect(x + U, PANEL + 20, 72, FLOOR - PANEL - 38, C["panel_hi"])
                     + rect(x + 4, PANEL + 22, 70, FLOOR - PANEL - 40, C["panel"]))
    parts.append(rect(0, PANEL - 6, W, 8, C["ink"]) + rect(0, PANEL - 4, W, 4, C["panel_hi"]))  # chair rail
    parts.append(rect(0, FLOOR - 8, W, 8, C["panel_lo"]) + rect(0, FLOOR - 8, W, U, C["panel_hi"]))
    parts.append(rect(0, FLOOR, W, H - FLOOR, C["floor"]))
    for i, y in enumerate(range(FLOOR, H, 18)):
        parts.append(rect(0, y, W, 18, C["floor2"] if i % 2 else C["floor"]) + rect(0, y + 16, W, U, C["seam"]))
        for x in range(-60 + (i % 3) * 50, W, 150):
            parts.append(rect(x, y, U, 16, C["seam"]))
    room_end = len(parts)

    # ---- window with the town outside
    parts.append(window(66, 40, 150, 150, dark, css))

    # ---- floor lamp between the window and the desk
    lx = 270
    parts.append(rect(lx - 3, 196, 6, 254, C["ink"]) + rect(lx - 1, 196, U, 252, C["metal"]))
    parts.append(blob(lx, 452, 26, 7, C["ink"]) + blob(lx, 450, 22, 4, C["metal"]))
    parts.append(f'<polygon points="{lx - 22},160 {lx + 22},160 {lx + 36},200 {lx - 36},200" fill="{C["ink"]}"/>'
                 f'<polygon points="{lx - 19},163 {lx + 19},163 {lx + 32},197 {lx - 32},197" fill="{C["shade"]}"/>')
    parts.append(rect(lx - 30, 192, 62, 4, C["ink"], ' fill-opacity=".25"'))

    # ---- desk with the CRT
    dx0, dx1, dtop = 318, 830, 352
    mx, my, mw, mh = 340, 10, 470, 318
    sx, sy, sw, sh = mx + 18, my + 18, mw - 36, mh - 58
    # under-desk shadow, legs, top
    parts.append(rect(dx0 + 10, dtop + 18, dx1 - dx0 - 20, H - dtop - 18, C["ink"], ' fill-opacity=".25"'))
    for x in (dx0 + 12, dx1 - 32):
        parts.append(rect(x, dtop + 16, 20, H - dtop - 16, C["ink"]) + rect(x + U, dtop + 16, 14, H - dtop - 16, C["desk_lo"])
                     + rect(x + U, dtop + 16, 4, H - dtop - 16, C["desk"]))
    parts.append(rect(dx0 + 32, dtop + 16, dx1 - dx0 - 64, 36, C["ink"]) + rect(dx0 + 34, dtop + 16, dx1 - dx0 - 68, 34, C["desk_lo"])
                 + rect(dx0 + 36, dtop + 16, dx1 - dx0 - 72, 30, C["desk"]))
    parts.append(rect((dx0 + dx1) // 2 - 16, dtop + 28, 32, 6, C["ink"]) + rect((dx0 + dx1) // 2 - 14, dtop + 29, 28, 3, C["metal"]))
    parts.append(box(dx0, dtop, dx1 - dx0, 18, C["desk"], C["desk_hi"], C["desk_lo"], C["ink"]))
    # monitor: neck, foot, body with a thick bezel
    parts.append(rect(mx + mw // 2 - 40, my + mh - 4, 80, dtop - my - mh + 4, C["ink"])
                 + rect(mx + mw // 2 - 38, my + mh - 4, 76, dtop - my - mh + 2, C["plastic_lo"]))
    parts.append(rect(mx + mw // 2 - 80, dtop - 10, 160, 10, C["ink"]) + rect(mx + mw // 2 - 78, dtop - 8, 156, 8, C["plastic"])
                 + rect(mx + mw // 2 - 78, dtop - 8, 156, U, C["plastic_hi"]))
    parts.append(stepped(mx, my, mw, mh, 4, C["ink"]) + stepped(mx + U, my + U, mw - 4, mh - 4, 3, C["plastic_lo"])
                 + stepped(mx + U, my + U, mw - 6, mh - 6, 3, C["plastic_hi"]) + stepped(mx + 6, my + 6, mw - 12, mh - 12, 3, C["plastic"]))
    # bezel bottom strip: vents, badge, power button with LED
    by_ = my + mh - 30
    for i in range(6):
        parts.append(rect(mx + 26 + i * 8, by_ + 8, 4, 10, C["plastic_lo"]))
    parts.append(rect(mx + mw // 2 - 24, by_ + 10, 48, 6, C["plastic_lo"]))
    parts.append(box(mx + mw - 62, by_ + 6, 22, 14, C["plastic"], C["plastic_hi"], C["plastic_lo"], C["ink"]))
    parts.append(rect(mx + mw - 32, by_ + 10, 8, 6, C["ink"]) + rect(mx + mw - 30, by_ + 11, 4, 4, "#7be38c"))
    # screen
    parts.append(stepped(sx - 6, sy - 6, sw + 12, sh + 12, 4, C["plastic_lo"]) + stepped(sx - 4, sy - 4, sw + 8, sh + 8, 4, C["ink"])
                 + stepped(sx, sy, sw, sh, 4, C["lcd"]))

    # ---- the player on screen (16px type, readable at README size)
    lt, dim, ghost = C["lcd_txt"], C["lcd_dim"], C["lcd_ghost"]
    defs.append('<filter id="glow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="1.8" result="b"/>'
                '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    scr = []
    px0, pw = sx + 14, sw - 28
    # header: playlist name, "now playing" dot blinking
    bars = 4
    scr.append(marquee("pl", px0, sy + 10, pw - bars * 9 - 6, playlist, dim, css, defs))
    # spectrum in the header's right corner
    for i in range(bars):
        bx = px0 + pw - bars * 9 + 3 + i * 9
        base = sy + 28
        css.append(f".sp{i} {{ transform-origin: 0 {base}px; animation: sp .8s steps(1) {-(i * .29) % .8:.2f}s infinite; }}")
        scr.append(rect(bx, base - 20, 6, 20, ghost))
        scr.append(f'<g class="sp{i}">{rect(bx, base - 20, 6, 20, C["eq"][min(i * 3, len(C["eq"]) - 1)])}</g>')
    css.append("@keyframes sp { 0% { transform: scaleY(1); } 25% { transform: scaleY(.4); } 50% { transform: scaleY(.7); }"
               " 75% { transform: scaleY(.3); } }")
    scr.append(rect(px0, sy + 34, pw, U, ghost))
    # cover + track + clock
    cy0 = sy + 44
    scr.append(rect(px0, cy0, 68, 68, ghost) + img(pixel_cover(now["art"], 32), px0 + 2, cy0 + 2, 64, 64))
    tx0 = px0 + 80
    # long track names take turns scrolling (the playing one first, together with the line above)
    name_x = px0 + 52
    turns, clock = {}, 1.5
    for i, tr in enumerate(tracks):
        label = f"{artist(tr)} - {tr['title']}"
        name_w = (px0 + pw - len(mmss(tr["durationMs"] / 1000)) * FS - 16 - name_x) // FS * FS
        if len(label) * FS > name_w or (i == 0 and len(label) * FS > (px0 + pw - tx0) // FS * FS):
            turns[i] = clock
            clock += roll_time(label) + 1.5
    cycle = clock + 1.5
    turn = lambda i: (turns[i], cycle) if i in turns else None
    scr.append(marquee("now", tx0, cy0 + 2, px0 + pw - tx0, f"{artist(now)} - {now['title']}", lt, css, defs, window=turn(0)))
    ticks = "".join(f'<g class="tk" style="animation-delay:{k - LOOP}s">{t(tx0, cy0 + 62, mmss(start + k).rjust(5, "0"), lt, size=32)}</g>'
                    for k in range(LOOP))
    css.append(f".tk {{ opacity: 0; animation: tk {LOOP}s steps(1) infinite; }}"
               f" @keyframes tk {{ 0% {{ opacity: 1; }} {100 / LOOP - .02:.4f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
    scr.append(t(tx0, cy0 + 62, "88:88", ghost, size=32) + ticks)
    scr.append(t(tx0 + 176, cy0 + 62, "/ " + mmss(dur), dim))
    # seek bar, synced with the clock
    ky = cy0 + 76
    f0, run = round(pw * start / dur), round(pw * LOOP / dur)
    scr.append(rect(px0, ky, pw, 6, ghost))
    css.append(f".fill {{ transform-origin: {px0}px 0; animation: fill {LOOP}s steps({LOOP}) infinite; }}"
               f" @keyframes fill {{ to {{ transform: scaleX({(f0 + run) / f0:.4f}); }} }}")
    scr.append(f'<g class="fill">{rect(px0, ky, f0, 6, lt)}</g>')
    # the playlist
    ly0, rh = ky + 14, 24
    for i, tr in enumerate(tracks):
        ry = ly0 + i * rh
        cur = i == 0
        if cur:
            scr.append(rect(px0 - 6, ry, pw + 12, rh - 2, ghost))
        col = lt if cur else dim
        scr.append(t(px0, ry + 19, str(i + 1), col))
        scr.append(img(pixel_cover(tr["art"], 10), px0 + 22, ry + 1, 20, 20))
        dur_s = mmss(tr["durationMs"] / 1000)
        scr.append(marquee(f"r{i}", name_x, ry + 3, px0 + pw - len(dur_s) * FS - 16 - name_x, f"{artist(tr)} - {tr['title']}", col,
                           css, defs, window=turn(i)))
        scr.append(t(px0 + pw, ry + 19, dur_s, col, "end"))
    parts.append(f'<g filter="url(#glow)">{"".join(scr)}</g>')
    # glass: scanlines, a soft reflection, darker corners
    for yy in range(sy + 2, sy + sh - 2, 3):
        parts.append(rect(sx + 2, yy, sw - 4, 1, "#000", ' fill-opacity=".18"'))
    parts.append(f'<polygon points="{sx + sw - 150},{sy + 6} {sx + sw - 60},{sy + 6} {sx + sw - 140},{sy + 70} {sx + sw - 196},{sy + 70}" fill="#fff" fill-opacity=".04"/>')

    # ---- things on the desk: a mug (steaming) and a stack of CDs
    mgx = dx0 + 22
    parts.append(rect(mgx, dtop - 26, 24, 26, C["ink"]) + rect(mgx + U, dtop - 24, 20, 24, C["bag"]) + rect(mgx + U, dtop - 24, 6, 24, C["bag_hi"]))
    parts.append(rect(mgx + 24, dtop - 20, 8, 14, C["ink"]) + rect(mgx + 24, dtop - 18, 4, 10, C["bag"]))
    for i in range(2):
        css.append(f".sm{i} {{ opacity: 0; animation: sm 3s steps(6) {i * 1.5}s infinite; }}")
        parts.append(f'<g class="sm{i}">{pixels(("#.", ".#", "#.", ".#"), mgx + 8 + i * 6, dtop - 40, "#ffffff", U)}</g>')
    css.append("@keyframes sm { 0% { opacity: 0; transform: translateY(0); } 30% { opacity: .5; } 100% { opacity: 0; transform: translateY(-14px); } }")

    # ---- rug, beanbag and the listener sinking into it
    bcx, bcy = 160, 420
    parts.append(blob(bcx + 10, 456, 160, 22, C["ink"], ' fill-opacity=".25"') + blob(bcx + 10, 452, 156, 20, C["rug"])
                 + blob(bcx + 10, 452, 136, 14, C["rug2"]))
    parts.append(blob(bcx + 8, bcy - 30, 88, 58, C["ink"]) + blob(bcx + 8, bcy - 30, 84, 54, C["bag_lo"])
                 + blob(bcx + 2, bcy - 36, 74, 46, C["bag"]) + blob(bcx - 26, bcy - 62, 20, 10, C["bag_hi"]))
    parts.append(blob(bcx, bcy, 118, 44, C["ink"]) + blob(bcx, bcy, 114, 40, C["bag_lo"]) + blob(bcx - 4, bcy - 4, 104, 34, C["bag"]))
    h_music, _ = kolobok_colors(tracks, a, p)
    kb = recolor_kolobok(ASSETS / "koloboks" / "music.png", h_music, white_phones=dark)
    S = 5
    kx, ky_ = bcx - 14 * S, bcy + 14 - 24 * S
    parts.append(img("data:image/png;base64," + base64.b64encode(kb).decode(), kx, ky_, 28 * S, 25 * S))
    parts.append(blob(bcx, bcy + 26, 116, 20, C["ink"]) + blob(bcx, bcy + 26, 113, 17, C["bag"])
                 + blob(bcx - 50, bcy + 20, 34, 5, C["bag_hi"]) + blob(bcx + 56, bcy + 22, 24, 4, C["bag_hi"]))
    for i, (art, dx, dly) in enumerate(((NOTE1, -40, 0), (NOTE2, 100, 1.3), (NOTE1, 120, 2.6))):
        nx, ny = kx + 20 + dx, ky_ + 10
        css.append(f".n{i} {{ opacity: 0; animation: nt 4s steps(16) {dly}s infinite; }}")
        parts.append(f'<g class="n{i}">{pixels(art, nx, ny, C["shade"] if dark else C["bag_lo"], 3)}</g>')
    css.append("@keyframes nt { 0% { opacity: 0; transform: translate(0, 0); } 10% { opacity: 1; }"
               " 70% { opacity: 1; } 100% { opacity: 0; transform: translate(-14px, -70px); } }")

    # ---- light
    if dark:
        defs.append(f'<radialGradient id="scr"><stop offset="0" stop-color="{lt}" stop-opacity=".22"/>'
                    f'<stop offset="1" stop-color="{lt}" stop-opacity="0"/></radialGradient>'
                    '<radialGradient id="lamp"><stop offset="0" stop-color="#ffd88a" stop-opacity=".34"/>'
                    '<stop offset="1" stop-color="#ffd88a" stop-opacity="0"/></radialGradient>'
                    '<radialGradient id="vig" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
                    '<stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>')
        parts.insert(room_end, f'<ellipse cx="{mx + mw // 2}" cy="{my + mh // 2}" rx="420" ry="300" fill="url(#scr)"/>'
                               f'<ellipse cx="{lx}" cy="210" rx="200" ry="190" fill="url(#lamp)"/>')
        parts.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    else:
        # sunbeam from the window across the wall and floor
        parts.insert(room_end, '<polygon points="66,40 216,40 420,480 190,480" fill="#fff6d8" fill-opacity=".16"/>')

    style = ("<style>" + font_face() + " " + " ".join(css) +
             " @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }</style>")
    clip = stepped(0, 0, W, H, 4, "#000").replace("<polygon", '<polygon id="roomshape"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">'
            f'<title>{esc(playlist)}: {esc(artist(now))} - {esc(now["title"])}</title>{style}'
            f'<defs>{"".join(defs)}<clipPath id="room">{clip}</clipPath></defs>'
            f'<g clip-path="url(#room)">{"".join(parts)}</g></svg>\n')
