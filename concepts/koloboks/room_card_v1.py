"""Playlist card as a scene in the kolobok world: a kolobok in headphones sits on a beanbag in his room
and listens to the playlist on the CRT on his desk. The monitor runs the player (what is playing, the
clock, the seek bar, all five tracks), the poster on the wall is the playing track's cover, and the
window shows night on the dark theme and day on the light one.

Same building blocks as player_card.py (font, colour skin, marquee, recoloured koloboks).
"""
import base64
import io

from PIL import Image

from player_card import (ASSETS, C, LOOP, U, cover_hue, esc, font_face, hx, kolobok_colors, mmss, palette, recolor_kolobok,
                         rect, stepped)

W, H = 838, 440
FLOOR = 318            # wall meets floor
SMALL = 8              # Press Start 2P native size, used on the monitor


def t(x, y, s, fill, anchor="start", size=SMALL, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="PS2P" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{extra}>{esc(s)}</text>')


def box(x, y, w, h, face, hi, lo, ink, up=True):
    a, b = (hi, lo) if up else (lo, hi)
    return (rect(x, y, w, h, ink) + rect(x + U, y + U, w - 2 * U, h - 2 * U, b)
            + rect(x + U, y + U, w - 3 * U, h - 3 * U, a) + rect(x + 2 * U, y + 2 * U, w - 4 * U, h - 4 * U, face))


def pixel_cover(art, n):
    """The cover squeezed to n x n pixels with a small palette: reads as pixel art, not a photo."""
    im = Image.open(io.BytesIO(base64.b64decode(art.split(",", 1)[1]))).convert("RGB")
    im = im.resize((n, n), Image.BOX).quantize(24, dither=Image.Dither.NONE).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def blob(cx, cy, rx, ry, fill):
    """Pixel ellipse: one 2px row at a time, edges snapped to the grid."""
    d = ""
    for y in range(-ry, ry, U):
        yy = (y + U / 2) / ry
        half = round(rx * max(0, 1 - yy * yy) ** .5 / U) * U
        if half:
            d += f"M{cx - half} {cy + y}h{2 * half}v{U}h-{2 * half}z"
    return f'<path d="{d}" fill="{fill}"/>'


def img(href, x, y, w, h, extra=""):
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" style="image-rendering:pixelated" href="{href}"{extra}/>'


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


def small_marquee(key, x, y, w, label, fill, css, defs, size=SMALL, base=None):
    """One line on the monitor; scrolls a character per step when it does not fit (see player_card.marquee)."""
    base = base if base is not None else size
    defs.append(f'<clipPath id="clip-{key}"><rect x="{x}" y="{y}" width="{w}" height="{size + 4}"/></clipPath>')
    if len(label) * size <= w:
        return t(x, y + base, label, fill, size=size)
    line = label + "  *  "
    span = len(line) * size
    css.append(f".mq-{key} {{ animation: mq-{key} {len(line) * .2:.2f}s steps({len(line)}) infinite; }}"
               f" @keyframes mq-{key} {{ to {{ transform: translateX(-{span}px); }} }}")
    run = "".join(t(x + k * span, y + base, line, fill, size=size) for k in range(-(-w // span) + 1))
    return f'<g clip-path="url(#clip-{key})"><g class="mq-{key}">{run}</g></g>'


def window(x, y, w, h, dark, css):
    """Night sky with twinkling stars and a moon, or a day sky with a drifting cloud; curtains on both sides."""
    out = box(x - 6, y - 6, w + 12, h + 12, C["frame"], C["frame_hi"], C["frame_lo"], C["ink"])
    out += f'<clipPath id="sky"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#sky)">'
    bands = ("#141a33", "#18203d", "#1d2648", "#222c52") if dark else ("#8fc4ec", "#9dcdf0", "#acd6f3", "#bcdff6")
    for i, col in enumerate(bands):
        out += rect(x, y + i * h // 4, w, h - i * h // 4, col)
    if dark:
        for i, (sx, sy) in enumerate(((.15, .14), (.7, .1), (.42, .3), (.85, .45), (.25, .6), (.6, .7))):
            css.append(f".st{i} {{ animation: tw 3s steps(1) {i * .55:.2f}s infinite; }}")
            out += f'<g class="st{i}">{rect(x + round(w * sx / U) * U, y + round(h * sy / U) * U, U, U, "#fff7d6")}</g>'
        css.append("@keyframes tw { 0% { opacity: 1; } 50% { opacity: .25; } }")
        mx, my = x + w - 40, y + 18
        out += stepped(mx, my, 22, 22, 3, "#f3ecc8") + stepped(mx + 8, my - 2, 20, 20, 3, bands[0])
    else:
        out += stepped(x + w - 42, y + 14, 26, 26, 3, "#fff1b0")
        cloud = (stepped(0, 10, 44, 14, 2, "#ffffff") + stepped(10, 2, 22, 14, 2, "#ffffff"))
        css.append(f".cl {{ animation: cl 40s steps(80) infinite; }} @keyframes cl {{ from {{ transform: translate({x - 50}px, {y + h // 2}px); }}"
                   f" to {{ transform: translate({x + w + 10}px, {y + h // 2}px); }} }}")
        out += f'<g class="cl">{cloud}</g>'
    out += "</g>"
    # cross bars
    out += rect(x + w // 2 - 2, y, 4, h, C["frame"]) + rect(x, y + h // 2 - 2, w, 4, C["frame"])
    # curtains
    for cx in (x - 18, x + w - 4):
        out += rect(cx, y - 14, 22, h + 40, C["curtain_lo"]) + rect(cx + 4, y - 14, 6, h + 40, C["curtain"])
        out += rect(cx + 14, y - 14, 4, h + 40, C["curtain"])
    out += rect(x - 26, y - 18, w + 52, 6, C["frame_lo"])  # rod
    return out


def card_svg(tracks, playlist, dark=True):
    C.clear()
    C.update(palette(tracks))
    a, p = C["hue_a"], C["hue_p"]
    wood = 28 / 360
    if dark:  # evening: dim walls, the monitor and the desk lamp light the room
        C.update(wall=hx(a, .16, .16), stripe=hx(a, .16, .175), floor=hx(wood, .3, .19), plank=hx(wood, .3, .14),
                 skirt=hx(wood, .3, .12), desk=hx(wood, .32, .26), desk_hi=hx(wood, .32, .34), desk_lo=hx(wood, .32, .16),
                 plastic=hx(.11, .1, .52), plastic_hi=hx(.11, .1, .62), plastic_lo=hx(.11, .1, .36),
                 frame=hx(wood, .28, .3), frame_hi=hx(wood, .28, .38), frame_lo=hx(wood, .28, .2),
                 curtain=hx(a, .35, .34), curtain_lo=hx(a, .35, .26), bag=hx(a, .4, .36), bag_hi=hx(a, .4, .44),
                 bag_lo=hx(a, .4, .26), rug=hx(p, .25, .24), rug2=hx(p, .25, .29), ink="#0c0a0b",
                 spk=hx(.1, .06, .2), spk_hi=hx(.1, .06, .3), spk_lo=hx(.1, .06, .12))
    else:     # daytime: bright walls, sunlight through the window
        C.update(wall=hx(a, .3, .8), stripe=hx(a, .3, .775), floor=hx(wood, .38, .55), plank=hx(wood, .38, .46),
                 skirt=hx(wood, .38, .4), desk=hx(wood, .4, .5), desk_hi=hx(wood, .4, .6), desk_lo=hx(wood, .4, .38),
                 plastic=hx(.11, .14, .8), plastic_hi=hx(.11, .14, .9), plastic_lo=hx(.11, .14, .62),
                 frame=hx(wood, .2, .92), frame_hi="#ffffff", frame_lo=hx(wood, .2, .76),
                 curtain=hx(a, .4, .66), curtain_lo=hx(a, .4, .58), bag=hx(a, .45, .56), bag_hi=hx(a, .45, .64),
                 bag_lo=hx(a, .45, .44), rug=hx(p, .3, .62), rug2=hx(p, .3, .68), ink="#2a211c",
                 spk=hx(.1, .06, .3), spk_hi=hx(.1, .06, .42), spk_lo=hx(.1, .06, .2))

    now = tracks[0]
    dur = now["durationMs"] / 1000
    start = round(min(67, dur * .3))
    artist = lambda tr: ", ".join(x["name"] for x in tr["artists"])
    parts, css, defs = [], [], []

    # room: wall with soft wallpaper stripes, skirting board, plank floor
    parts.append(rect(0, 0, W, FLOOR, C["wall"]))
    for x in range(12, W, 36):
        parts.append(rect(x, 0, 12, FLOOR, C["stripe"]))
    parts.append(rect(0, FLOOR, W, H - FLOOR, C["floor"]))
    for i, y in enumerate(range(FLOOR + 22, H, 24)):
        parts.append(rect(0, y, W, U, C["plank"]))
        for x in range(-80 + (i % 2) * 70, W, 140):
            parts.append(rect(x, y - 22, U, 22, C["plank"]))
    parts.append(rect(0, FLOOR - 10, W, 10, C["skirt"]) + rect(0, FLOOR - 10, W, U, C["desk_hi"]))

    room_end = len(parts)  # night glow from the screen and the lamp goes right over the wall and floor

    # poster: the playing track's cover, pixelated, taped to the wall
    px_, py_ = 40, 46
    parts.append(rect(px_ - 8, py_ - 8, 144, 144, C["ink"]) + rect(px_ - 6, py_ - 6, 140, 140, "#efe9dc"))
    parts.append(img(pixel_cover(now["art"], 32), px_, py_, 128, 128))
    for tx_ in (px_ - 12, px_ + 112):
        parts.append(rect(tx_, py_ - 12, 28, 10, "#e8dca0", ' fill-opacity=".85"'))

    # shelf with the playlist as CD cases: one case per track, spine in its cover's colour,
    # the playing one stands taller (pulled half out)
    shx, shy = 196, 214
    for i, tr in enumerate(tracks):
        hue = cover_hue(tr.get("art"))
        spine = hx(hue, .4, .42 if dark else .5) if hue is not None else hx(a, .05, .55)
        cx_ = shx + 12 + i * 22
        lift = 8 if i == 0 else 0
        top = shy - 46 - lift
        parts.append(rect(cx_, top, 18, 46 + lift, C["ink"]) + rect(cx_ + U, top + U, 14, 42 + lift, spine))
        parts.append(rect(cx_ + 6, top + 8, 2, 24, "#fff", ' fill-opacity=".35"'))
    parts.append(img(pixel_cover(now["art"], 12), shx + 128, shy - 48, 48, 48))
    parts.append(box(shx, shy, 190, 10, C["desk"], C["desk_hi"], C["desk_lo"], C["ink"]))
    for bx_ in (shx + 18, shx + 160):
        parts.append(rect(bx_, shy + 10, 6, 14, C["ink"]) + rect(bx_ + 6, shy + 10, 6, 6, C["ink"]))

    # window
    parts.append(window(690, 50, 110, 150, dark, css))

    # floor lamp under the window: lit in the evening
    lpx = 772
    if dark:
        defs.append('<radialGradient id="lamp"><stop offset="0" stop-color="#ffd98a" stop-opacity=".28"/>'
                    '<stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>')
        parts.insert(room_end, f'<ellipse cx="{lpx}" cy="246" rx="190" ry="170" fill="url(#lamp)"/>')
    parts.append(rect(lpx - 2, 252, 4, 150, C["ink"]) + blob(lpx, 404, 22, 6, C["ink"]))
    shade = "#ffe6a8" if dark else hx(a, .3, .7)
    parts.append(f'<polygon points="{lpx - 18},226 {lpx + 18},226 {lpx + 30},254 {lpx - 30},254" fill="{C["ink"]}"/>'
                 f'<polygon points="{lpx - 16},229 {lpx + 16},229 {lpx + 26},251 {lpx - 26},251" fill="{shade}"/>')

    # plant in the corner, swaying a little
    pot, pot_rim = hx(.04, .45, .34 if dark else .45), hx(.04, .45, .4 if dark else .52)
    leaf, leaf_hi = hx(.33, .35, .34 if dark else .42), hx(.33, .35, .44 if dark else .54)
    leaves = "".join(blob(lx, ly, rx + 2, ry + 2, C["ink"]) + blob(lx, ly, rx, ry, leaf) + blob(lx - 3, ly - 3, rx // 2, ry // 2, leaf_hi)
                     for lx, ly, rx, ry in ((50, 330, 18, 10), (82, 322, 18, 10), (66, 306, 12, 18), (44, 300, 10, 14), (90, 296, 10, 14)))
    css.append(".plant { transform-origin: 66px 352px; animation: sway 4s steps(4) infinite alternate; }"
               " @keyframes sway { from { transform: rotate(-1.5deg); } to { transform: rotate(1.5deg); } }")
    parts.append(f'<g class="plant">{leaves}</g>')
    parts.append(rect(40, 356, 52, 48, C["ink"]) + rect(42, 358, 48, 44, pot))
    parts.append(rect(36, 352, 60, 10, C["ink"]) + rect(38, 354, 56, 6, pot_rim))

    # rug and beanbag with the listener sunk into it
    parts.append(blob(240, 412, 160, 22, C["rug"]) + blob(240, 412, 140, 16, C["rug2"]))
    bcx, bcy = 240, 376
    # the bag's back rises behind him, so he sits in a hollow rather than on a cushion
    parts.append(blob(bcx + 6, bcy - 22, 78, 50, C["ink"]) + blob(bcx + 6, bcy - 22, 74, 46, C["bag_lo"])
                 + blob(bcx + 2, bcy - 26, 66, 40, C["bag"]) + blob(bcx - 24, bcy - 48, 18, 8, C["bag_hi"]))
    parts.append(blob(bcx, bcy, 104, 44, C["ink"]) + blob(bcx, bcy, 100, 40, C["bag_lo"]) + blob(bcx - 4, bcy - 4, 92, 34, C["bag"]))
    h_music, _ = kolobok_colors(tracks, a, p)
    kb = recolor_kolobok(ASSETS / "koloboks" / "music.png", h_music, white_phones=dark)
    S = 4
    kx, ky = bcx - 14 * S, bcy + 6 - 24 * S
    parts.append(img("data:image/png;base64," + base64.b64encode(kb).decode(), kx, ky, 28 * S, 25 * S))
    parts.append(blob(bcx, bcy + 22, 100, 18, C["ink"]) + blob(bcx, bcy + 22, 97, 15, C["bag"])
                 + blob(bcx - 40, bcy + 16, 30, 5, C["bag_hi"]) + blob(bcx + 50, bcy + 18, 22, 4, C["bag_hi"]))
    # notes float up from the headphones
    for i, (art, dx, dly) in enumerate(((NOTE1, -26, 0), (NOTE2, 36, 1.3), (NOTE1, 80, 2.6))):
        nx, ny = kx + 16 + dx, ky + 6
        css.append(f".n{i} {{ opacity: 0; animation: nt 4s steps(16) {dly}s infinite; }}")
        parts.append(f'<g class="n{i}">{pixels(art, nx, ny, C["title_b"], 3)}</g>')
    css.append("@keyframes nt { 0% { opacity: 0; transform: translate(0, 0); } 10% { opacity: 1; }"
               " 70% { opacity: 1; } 100% { opacity: 0; transform: translate(-16px, -64px); } }")

    # desk
    dx0, dx1, dtop = 350, 730, 262
    parts.append(box(dx0, dtop, dx1 - dx0, 14, C["desk"], C["desk_hi"], C["desk_lo"], C["ink"]))
    for lx in (dx0 + 10, dx1 - 26):
        parts.append(rect(lx, dtop + 14, 16, 124, C["ink"]) + rect(lx + U, dtop + 14, 12, 122, C["desk_lo"]))
    parts.append(rect(dx0 + 26, dtop + 14, dx1 - dx0 - 52, 30, C["ink"]) +
                 rect(dx0 + 28, dtop + 14, dx1 - dx0 - 56, 28, C["desk"]))  # drawer front
    parts.append(rect((dx0 + dx1) // 2 - 12, dtop + 26, 24, 4, C["desk_hi"]))

    # speakers either side of the monitor, cones thumping on the beat
    for i, spx in enumerate((dx0 + 6, dx1 - 40)):
        parts.append(box(spx, dtop - 60, 34, 60, C["spk"], C["spk_hi"], C["spk_lo"], C["ink"]))
        parts.append(blob(spx + 17, dtop - 44, 7, 7, C["ink"]))
        cone = blob(spx + 17, dtop - 20, 11, 11, C["ink"]) + blob(spx + 17, dtop - 20, 8, 8, C["spk_lo"]) + blob(spx + 17, dtop - 20, 3, 3, C["spk_hi"])
        css.append(f".sk{i} {{ transform-origin: {spx + 17}px {dtop - 20}px; animation: thump .5s steps(1) infinite; }}")
        parts.append(f'<g class="sk{i}">{cone}</g>')
    css.append("@keyframes thump { 0% { transform: scale(1.18); } 30% { transform: scale(1); } }")

    # CRT monitor
    mx, my, mw, mh = 397, 24, 286, 214
    parts.append(rect(mx + mw // 2 - 30, my + mh, 60, dtop - my - mh, C["plastic_lo"]))
    parts.append(rect(mx + mw // 2 - 56, dtop - 8, 112, 8, C["ink"]) + rect(mx + mw // 2 - 54, dtop - 6, 108, 6, C["plastic"]))
    parts.append(stepped(mx, my, mw, mh, 3, C["ink"]) + stepped(mx + U, my + U, mw - 4, mh - 4, 2, C["plastic_hi"])
                 + stepped(mx + 6, my + 6, mw - 10, mh - 10, 2, C["plastic"]))
    parts.append(rect(mx + mw - 30, my + mh - 16, 8, 4, "#7ee08a"))  # power LED
    for i in range(4):
        parts.append(rect(mx + 20 + i * 8, my + mh - 15, 4, U, C["plastic_lo"]))
    sx, sy, sw, sh = mx + 14, my + 14, mw - 28, mh - 40
    parts.append(stepped(sx - 4, sy - 4, sw + 8, sh + 8, 3, C["ink"]) + stepped(sx, sy, sw, sh, 3, C["lcd"]))
    # screen: the player
    lt, dim = C["lcd_txt"], C["lcd_dim"]
    parts.append(small_marquee("pl", sx + 10, sy + 8, sw - 20, playlist, dim, css, defs))
    parts.append(rect(sx + 10, sy + 22, sw - 20, U, C["lcd_ghost"]))
    defs.append('<filter id="glow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
                '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    scr = [small_marquee("now", sx + 10, sy + 30, sw - 20, f"{artist(now)} - {now['title']}", lt, css, defs, 16, 15)]
    ticks = "".join(f'<g class="tk" style="animation-delay:{k - LOOP}s">{t(sx + 10, sy + 70, mmss(start + k).rjust(5, "0"), lt, size=16)}</g>'
                    for k in range(LOOP))
    css.append(f".tk {{ opacity: 0; animation: tk {LOOP}s steps(1) infinite; }}"
               f" @keyframes tk {{ 0% {{ opacity: 1; }} {100 / LOOP - .02:.4f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
    scr.append(t(sx + 10, sy + 70, "88:88", C["lcd_ghost"], size=16) + ticks)
    scr.append(t(sx + 96, sy + 70, "/ " + mmss(dur), dim))
    # tiny spectrum next to the clock
    for i in range(10):
        bxx = sx + sw - 92 + i * 8
        css.append(f".sp{i} {{ transform-origin: 0 {sy + 72}px; animation: sp .9s steps(1) {-(i * .37) % .9:.2f}s infinite; }}")
        scr.append(f'<g class="sp{i}">{rect(bxx, sy + 72 - 18, 6, 18, C["eq"][min(i, len(C["eq"]) - 1)])}</g>')
    css.append("@keyframes sp { 0% { transform: scaleY(1); } 25% { transform: scaleY(.4); } 50% { transform: scaleY(.75); }"
               " 75% { transform: scaleY(.25); } }")
    # seek bar synced with the clock
    kx0, kw = sx + 10, sw - 20
    f0, run = round(kw * start / dur), round(kw * LOOP / dur)
    scr.append(rect(kx0, sy + 82, kw, 4, C["lcd_ghost"]))
    css.append(f".fill {{ transform-origin: {kx0}px 0; animation: fill {LOOP}s steps({LOOP}) infinite; }}"
               f" @keyframes fill {{ to {{ transform: scaleX({(f0 + run) / f0:.4f}); }} }}")
    scr.append(f'<g class="fill">{rect(kx0, sy + 82, f0, 4, lt)}</g>')
    # playlist
    for i, tr in enumerate(tracks):
        ry = sy + 96 + i * 16
        cur = i == 0
        if cur:
            scr.append(rect(sx + 6, ry - 2, sw - 12, 15, C["lcd_ghost"]))
        col = lt if cur else dim
        scr.append(t(sx + 10, ry + 9, ">" if cur else str(i + 1), col))
        scr.append(img(pixel_cover(tr["art"], 6), sx + 22, ry, 12, 12))
        scr.append(small_marquee(f"r{i}", sx + 40, ry + 1, sw - 40 - 52, f"{artist(tr)} - {tr['title']}", col, css, defs))
        scr.append(t(sx + sw - 10, ry + 9, mmss(tr["durationMs"] / 1000), col, "end"))
    parts.append(f'<g filter="url(#glow)">{"".join(scr)}</g>')
    for yy in range(sy + 2, sy + sh - 2, 3):
        parts.append(rect(sx + 2, yy, sw - 4, 1, "#000", ' fill-opacity=".25"'))
    parts.append(rect(sx + sw - 70, sy + 6, 50, 4, "#fff", ' fill-opacity=".06"') + rect(sx + sw - 50, sy + 12, 34, 4, "#fff", ' fill-opacity=".05"'))

    # screen glow spilling into the room at night
    if dark:
        defs.append(f'<radialGradient id="spill"><stop offset="0" stop-color="{C["lcd_txt"]}" stop-opacity=".16"/>'
                    f'<stop offset="1" stop-color="{C["lcd_txt"]}" stop-opacity="0"/></radialGradient>')
        parts.insert(room_end, f'<ellipse cx="{mx + mw // 2}" cy="{my + mh // 2}" rx="330" ry="230" fill="url(#spill)"/>')

    # card frame: pixel-rounded border around the scene
    outline = (f'<path fill-rule="evenodd" fill="{C["ink"]}" d="M0 0H{W}V{H}H0Z M6 6H{W - 6}V{H - 6}H6Z"/>')
    parts.append(outline)
    defs.append(f'<clipPath id="room"><path d="{stepped_path(0, 0, W, H, 4)}"/></clipPath>')

    style = ("<style>" + font_face() + " " + " ".join(css) +
             " @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">'
            f'<title>{esc(playlist)}</title>{style}<defs>{"".join(defs)}</defs>'
            f'<g clip-path="url(#room)">{"".join(parts)}</g></svg>\n')


def stepped_path(x, y, w, h, steps):
    poly = stepped(x, y, w, h, steps, "#000")
    pts = poly.split('points="')[1].split('"')[0]
    return "M" + pts.replace(" ", " L") + "Z"
