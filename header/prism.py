"""README header: the site's DverkaSK logo (every letter in its own style) firing prism rays made of 1337s.

Every shot has two acts. Charge: the letter that is about to fire swells and shakes harder and harder, sparks
fly into it, rings close in on it, an aiming line along the coming ray blinks faster and faster, and before
the heavy ones the scene dims and the camera leans in. Then one beat of stillness, and the release: a white
frame, the ray across the whole picture at once and twice as thick as it will settle, the letter thrown back,
the camera shaken.

The loop is 24 beats at 150 BPM: two single shots that answer each other, a heavy one, two crossed pairs,
a heavy one, a pair at the back, then all eight letters charge together and fire. Rays run on four slopes
only, so they stay parallel or cross cleanly. Each 1337 gets its own look the way the marquee on the site's
monitor does it (random font, bright colour, sometimes an outline), but all sit at one height on the ray's
axis. Everything is hard-edged and drawn frame by frame, not glows; a ray ends by collapsing into a line,
the way the site's CRT switches off.

python header/prism.py            -> header/header.svg
Fonts: the logo's Google Fonts in header/drafts/fonts (see drafts/beams/gen.py), the 1337s from C:/Windows/Fonts.
"""
import base64
import colorsys
import io
import math
import os
import random
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'drafts', 'beams'))
import gen  # noqa: E402
import gen2  # noqa: E402
from gen import CYAN, LIME, MAG, VOID, W, YEL  # noqa: E402

H, BASE, FS = 340, 198, 118
SEED = 1337
WIN = 'C:/Windows/Fonts'
# the marquee's looks: (font file, slant in degrees for the italic it fakes)
FONTS = [
    (os.path.join(gen.FD, 'PressStart2P-Regular.ttf'), 0), (f'{WIN}/impact.ttf', 0), (f'{WIN}/ariblk.ttf', 0),
    (f'{WIN}/comicbd.ttf', 0), (f'{WIN}/georgiaz.ttf', 0), (f'{WIN}/verdana.ttf', 0), (f'{WIN}/courbd.ttf', 0),
    (f'{WIN}/tahomabd.ttf', 12), (f'{WIN}/times.ttf', 0),
]
WORD = '1337'
ORANGE = '#ff3b00'
PRISM = [MAG, YEL, LIME, CYAN]
SPECTRUM = ['#ff2a2a', '#ff9a00', '#ffe600', '#3ddc00', '#00cfff', '#9a3cff']   # the steps of a ray's edge, copper-bar style
INK = '#07001a'
PX = 3                # one sprite pixel on screen: effects are low-res sprites, the way the engines of the day drew them
# kill feed icons, CS-style: one character = one 2px square
RIFLE = ("###......................", "########################.", "#########################", "####..####.###...........", "##.....###..###..........", ".......##....##..........")
SNIPER = ("...........#######............", "............#####.............", "###...........................", "##############################",
          "###########################...", "####...###....#...............", "##.....##.....................")
BLAST = ("....#....", ".#..#..#.", "..#####..", ".#######.", "#########", ".#######.", "..#####..", ".#..#..#.", "....#....")

BEAT = .4
LOOP = 24 * BEAT        # 9.6 s
T0 = 1.75               # the logo has landed; the loop's clock starts here
LEAD = .3               # nothing fires in the first moments of a loop, so anticipation fits before it
SLOPE = dict(A=13, B=24, C=38, D=58)
# kind of shot: (layer brightness, half-angle of the fan in degrees, hold in seconds, recoil in px, flash size, charge in seconds)
KIND = dict(
    pair=(.55, 2.4, 1.0, 6, .66, .55),
    shot=(.82, 3.5, 1.35, 10, .95, .7),
    heavy=(1.0, 5.4, 2.0, 20, 1.55, 1.05),
    fan=(1.0, 3.9, 1.4, 13, 1.05, 1.55),
)
# the score: (beat it fires on, letter, side, up/down, slope, kind)
SCORE = [
    (1.75, 'D', 'R', 'D', 'A', 'shot'),
    (3.75, 'K', 'L', 'U', 'A', 'shot'),
    (6.5, 'S', 'L', 'D', 'A', 'heavy'),
    # two crossed pairs
    (8.75, 'v', 'R', 'U', 'B', 'shot'), (8.75, 'a', 'L', 'U', 'B', 'shot'),
    (10.5, 'e', 'R', 'D', 'B', 'shot'), (10.5, 'k', 'L', 'D', 'B', 'shot'),
    (13.0, 'v', 'R', 'U', 'A', 'heavy'),
    (14.5, 'r', 'L', 'U', 'C', 'pair'), (14.5, 'r', 'R', 'U', 'C', 'pair'),
    # all eight charge together and go from the middle outwards
    (19.0, 'r', 'L', 'D', 'D', 'fan'), (19.0, 'k', 'R', 'D', 'D', 'fan'), (19.125, 'e', 'L', 'U', 'C', 'fan'), (19.125, 'a', 'R', 'U', 'C', 'fan'),
    (19.25, 'v', 'L', 'D', 'B', 'fan'), (19.25, 'S', 'R', 'D', 'B', 'fan'), (19.375, 'D', 'L', 'U', 'A', 'fan'), (19.375, 'K', 'R', 'U', 'A', 'fan'),
]
FAN_BEAT = 19.0
ORDER = dict(pair=0, shot=1, fan=2, heavy=3)   # what is drawn over what


def word_path(path, slant):
    """`WORD` as one path centred on its own box. Returns (d, width, height) in font-size-100 units."""
    f = TTFont(path)
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    s = 100.0 / upm
    x, boxes = 0, []
    for ch in WORD:
        gn = cmap[ord(ch)]
        bp = BoundsPen(gs)
        gs[gn].draw(bp)
        boxes.append((x, bp.bounds))
        x += f['hmtx'][gn][0]
    x0 = min(off + b[0] for off, b in boxes) * s
    x1 = max(off + b[2] for off, b in boxes) * s
    y0 = min(b[1] for _, b in boxes) * s
    y1 = max(b[3] for _, b in boxes) * s
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = math.tan(math.radians(slant))
    pen = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for (off, _), ch in zip(boxes, WORD):
        gs[cmap[ord(ch)]].draw(TransformPen(pen, (s, 0, k * s, -s, off * s - cx - k * cy, cy)))
    return pen.getCommands(), x1 - x0, y1 - y0


def hsl(h, s, l, k=1.0):
    r, g, b = colorsys.hls_to_rgb(h % 1, l, s)
    return '#' + ''.join(f'{round(min(1, c * k) * 255):02x}' for c in (r, g, b))


def dim(c, k):
    return '#' + ''.join(f'{round(int(c[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))


def pc(t):
    return f'{min(LOOP, max(0, t)) / LOOP * 100:.3f}%'


def burst(n, r1, r0, rot=0.0, sx=1.0):
    """Spiky star polygon points: n spikes, outer/inner radius, stretched along x by sx."""
    pts = []
    for i in range(n * 2):
        a = math.radians(rot) + math.pi * i / n
        r = r1 if i % 2 == 0 else r0
        pts.append(f'{math.cos(a) * r * sx:.1f},{math.sin(a) * r:.1f}')
    return ' '.join(pts)


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def pixel_burst(layers, n, rot=0.0, sx=1.0, seed=0, hollow=None, thin=1.0):
    """A burst as a small sprite, hard pixels only. layers: [(outer r, inner r, colour)] from the outside in,
    each meeting the next through a checkerboard. hollow=(r1, r0) cuts the middle out (the blast leaving a ring);
    thin < 1 keeps that share of the pixels (the ring breaking up into embers)."""
    R = random.Random(seed)
    rmax = layers[0][0] * 1.2 + 3
    w, h = int(2 * rmax * sx) // 2 * 2 + 4, int(2 * rmax) // 2 * 2 + 4
    cx, cy = w / 2, h / 2
    jit = [R.uniform(.82, 1.18) for _ in range(n * 2)]

    def star(r1, r0, turn=0.0):
        return [(cx + math.cos(math.radians(rot + turn) + math.pi * i / n) * (r1 if i % 2 == 0 else r0) * jit[i] * sx,
                 cy + math.sin(math.radians(rot + turn) + math.pi * i / n) * (r1 if i % 2 == 0 else r0) * jit[i]) for i in range(n * 2)]

    def mask(pts):
        m = Image.new('L', (w, h), 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        return m

    checker = Image.new('L', (w, h), 0)
    checker.putdata([255 if (i % w + i // w) % 2 == 0 else 0 for i in range(w * h)])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if thin >= 1:
        im.paste(rgb(INK), mask=mask(star(layers[0][0] + 1.6, layers[0][1] + 1.6)))
    for li, (r1, r0, col) in enumerate(layers):
        if li:
            edge = mask(star(r1 + 1.8, r0 + 1.8, li * 9))
            im.paste(rgb(col), mask=Image.composite(edge, Image.new('L', (w, h), 0), checker))
        im.paste(rgb(col), mask=mask(star(r1, r0, li * 9)))
    if hollow:
        hole = mask(star(hollow[0], hollow[1]))
        soft = Image.composite(mask(star(hollow[0] + 2, hollow[1] + 2)), Image.new('L', (w, h), 0), checker)
        im.paste((0, 0, 0, 0), mask=soft)
        im.paste((0, 0, 0, 0), mask=hole)
    if thin < 1:
        px = im.load()
        for y in range(h):
            for x in range(w):
                if px[x, y][3] and (R.random() > thin or (x + y) % 2):
                    px[x, y] = (0, 0, 0, 0)
    return im


def sprite_def(name, im):
    buf = io.BytesIO()
    im.save(buf, 'PNG', optimize=True)
    w, h = im.size
    return (f'<image id="{name}" x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" style="image-rendering:pixelated" '
            f'href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/>')


def run_path(path, s_, size, x, y):
    """Any text in any font file as one path, baseline at (x, y). Returns (d, width)."""
    f = TTFont(path)
    gs, cmap, k = f.getGlyphSet(), f.getBestCmap(), size / f['head'].unitsPerEm
    pen, cx = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')), x
    for ch in s_:
        gn = cmap.get(ord(ch))
        if gn:
            gs[gn].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
            cx += f['hmtx'][gn][0] * k
    return pen.getCommands(), cx - x


def dots(art, x, y, u=2):
    return ''.join(f'M{x + c * u} {y + r * u}h{u}v{u}h-{u}z' for r, row in enumerate(art) for c, ch in enumerate(row) if ch == '#')


def letter_centres(fs, cx, base):
    """Where each letter of the logo sits: the same walk gen2.logo does."""
    items, x = [], 0
    for fn, ch, sc, kind in gen2.SPEC:
        size = fs * sc
        _, adv = gen.glyph(fn, ch, size)
        lead = fs * .06 if kind == 'S' else (fs * .08 if kind == 'K' else 0)
        pad = size * .2 if kind == 'r' else (size * .24 + 6 if kind == 'K' else 0)
        x += lead
        items.append((fn, ch, size, kind, x + pad / 2))
        x += adv + pad
    x0, out = cx - x / 2, {}
    for fn, ch, size, kind, lx in items:
        bx0, by0, bx1, by1 = gen.bbox(fn, ch, size)
        gy = (base - fs * .36) - (by0 + by1) / 2 if kind in ('r', 'K') else base
        out[kind] = (x0 + lx + (bx0 + bx1) / 2, gy + (by0 + by1) / 2)
    return out


def exit_length(ox, oy, ang):
    """How far a ray from (ox, oy) travels before it has left the frame."""
    c, s = math.cos(ang), math.sin(ang)
    ts = []
    if c > 1e-6:
        ts.append((W - ox) / c)
    if c < -1e-6:
        ts.append(-ox / c)
    if s > 1e-6:
        ts.append((H - oy) / s)
    if s < -1e-6:
        ts.append(-oy / s)
    return min(ts)


def build():
    R = random.Random(SEED)
    defs, logo, lw = gen2.logo_block(FS, W / 2, BASE)
    where = letter_centres(FS, W / 2, BASE)
    faces = []
    for i, (path, slant) in enumerate(FONTS):
        d, w, h = word_path(path, slant)
        defs += f'<path id="w{i}" d="{d}"/>'
        faces.append((w, h))
    defs += (f'<radialGradient id="halo"><stop offset="0" stop-color="{VOID}" stop-opacity=".8"/><stop offset=".62" stop-color="{VOID}" stop-opacity=".45"/>'
             f'<stop offset="1" stop-color="{VOID}" stop-opacity="0"/></radialGradient>'
             '<pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="3" height="1" fill="#000" opacity=".2"/></pattern>')

    for r in range(4):
        A, B = PRISM[r], PRISM[(r + 2) % 4]
        defs += (sprite_def(f'e1_{r}', pixel_burst([(11, 3, '#ffffff')], 4, 45, 1, r))
                 + sprite_def(f'e2_{r}', pixel_burst([(22, 12, A), (13, 7, '#ffffff')], 11, 10, 1.5, 10 + r))
                 + sprite_def(f'e3_{r}', pixel_burst([(30, 19, B), (21, 12, A), (10, 5, '#ffffff')], 13, 0, 1.6, 20 + r))
                 + sprite_def(f'e4_{r}', pixel_burst([(34, 24, A)], 13, 8, 1.6, 30 + r, hollow=(25, 17), thin=.9))
                 + sprite_def(f'e5_{r}', pixel_burst([(38, 30, B)], 13, 16, 1.6, 40 + r, hollow=(29, 23), thin=.45))
                 + sprite_def(f'fa_{r}', pixel_burst([(27, 15, A), (16, 9, '#ffffff')], 8, 0, 1, 50 + r))
                 + sprite_def(f'fb_{r}', pixel_burst([(27, 15, '#ffffff'), (16, 9, B)], 8, 22.5, 1, 60 + r)))
    defs += (sprite_def('F1', pixel_burst([(22, 6, '#ffffff')], 4, 45, 3, 71))
             + sprite_def('F2', pixel_burst([(36, 23, YEL), (23, 13, '#ffffff')], 17, 4, 3.1, 72))
             + sprite_def('F3', pixel_burst([(47, 32, MAG), (35, 22, YEL), (20, 10, '#ffffff')], 19, 11, 3.1, 73))
             + sprite_def('F4', pixel_burst([(52, 40, CYAN)], 19, 0, 3.1, 74, hollow=(42, 31), thin=.9))
             + sprite_def('F5', pixel_burst([(56, 46, MAG)], 19, 9, 3.1, 75, hollow=(47, 38), thin=.45)))

    # ---- timing every kind of shot shares: the ray, its smear frames, the flash frames, the thump, the debris
    css = ''
    for kind, (_, _, hold, _, _, ch) in KIND.items():
        out = hold + .2
        css += (f'@keyframes s_{kind}{{0%{{transform:translateX(0) scale(.01,.5);opacity:0;animation-timing-function:cubic-bezier(.05,.9,.15,1)}}'
                f'{pc(.004)}{{opacity:1}}'
                f'{pc(.07)}{{transform:translateX(0) scale(1.1,2);animation-timing-function:ease-out}}'
                f'{pc(.17)}{{transform:translateX(0) scale(1.02,1.28);animation-timing-function:ease-in-out}}'
                f'{pc(.32)}{{transform:translateX(0) scale(1,1);animation-timing-function:linear}}'
                f'{pc(hold)}{{transform:translateX(0) scale(1.05,1);opacity:1;animation-timing-function:cubic-bezier(.6,0,.9,.4)}}'
                f'{pc(hold + .07)}{{transform:translateX(0) scale(1.08,.035);opacity:1;animation-timing-function:cubic-bezier(.7,0,1,.6)}}'
                f'{pc(out - .002)}{{transform:translateX(900px) scale(1.08,.035);opacity:1}}'
                f'{pc(out)},100%{{transform:translateX(900px) scale(1.08,.035);opacity:0}}}}'
                f'.s_{kind}{{animation:s_{kind} {LOOP}s infinite both}}'
                # a ray dims as it ages, so the one fired after it reads as nearer
                f'@keyframes a_{kind}{{0%,{pc(.4)}{{opacity:0}}{pc(hold)},100%{{opacity:.46}}}}'
                f'.a_{kind}{{animation:a_{kind} {LOOP}s linear infinite both}}')
        # ---- the charge, clocked from its own start: the aura grows, then is sucked in a beat before the shot
        css += (f'@keyframes co_{kind}{{0%{{transform:scale(.1);opacity:0;animation-timing-function:cubic-bezier(.3,.1,.7,.8)}}{pc(.03)}{{opacity:1}}'
                f'{pc(ch - .12)}{{transform:scale(1);opacity:1;animation-timing-function:ease-out}}{pc(ch - .09)}{{transform:scale(1.22);opacity:1;animation-timing-function:ease-in}}'
                f'{pc(ch - .02)}{{transform:scale(.08);opacity:1}}{pc(ch)},100%{{transform:scale(.08);opacity:0}}}}'
                f'.co_{kind}{{animation:co_{kind} {LOOP}s infinite both}}')
        # the aiming line blinks, faster and faster, then holds
        kf, tt, gap, on = '0%{opacity:0}', .06, .15, True
        while tt < ch - .14:
            kf += f'{pc(tt)}{{opacity:{".85" if on else "0"}}}'
            tt += gap
            gap = max(.035, gap * .8)
            on = not on
        kf += f'{pc(ch - .14)}{{opacity:1}}{pc(ch)},100%{{opacity:0}}'
        css += f'@keyframes aim_{kind}{{{kf}}}.aim_{kind}{{opacity:0;animation:aim_{kind} {LOOP}s steps(1) infinite both}}'
    frame = lambda name, t0, t1: (f'@keyframes {name}{{0%{{opacity:0}}{pc(max(.002, t0))}{{opacity:1}}{pc(t1)},100%{{opacity:0}}}}'
                                  f'.{name}{{opacity:0;animation:{name} {LOOP}s steps(1) infinite both}}')
    css += frame('w1', 0, .075) + frame('w2', .075, .14)
    css += ''.join(frame(f'e{i + 1}', i * .07, (i + 1) * .07) for i in range(5))
    css += (f'@keyframes th{{0%{{transform:none}}{pc(.07)}{{transform:scale(1.34)}}{pc(.16)}{{transform:scale(.93)}}{pc(.25)},100%{{transform:none}}}}'
            f'.th{{animation:th {LOOP}s infinite both}}'
            f'@keyframes db{{0%{{transform:translateX(0) rotate(0);opacity:0;animation-timing-function:cubic-bezier(.1,.7,.3,1)}}{pc(.004)}{{opacity:1}}'
            f'{pc(.55)}{{transform:translateX(var(--d)) rotate(300deg);opacity:1}}{pc(.57)},100%{{transform:translateX(var(--d)) rotate(300deg);opacity:0}}}}'
            f'.db{{opacity:0;animation:db {LOOP}s infinite both}}'
            # sparks pulled into the letter, and rings closing on it
            f'@keyframes cv{{0%{{transform:translateX(var(--r)) scale(1);opacity:0;animation-timing-function:cubic-bezier(.55,0,1,.55)}}{pc(.02)}{{opacity:1}}'
            f'{pc(.32)}{{transform:translateX(8px) scale(.4);opacity:1}}{pc(.34)},100%{{transform:translateX(8px) scale(.4);opacity:0}}}}'
            f'.cv{{opacity:0;animation:cv {LOOP}s infinite both}}'
            f'@keyframes rg{{0%{{transform:rotate(0deg) scale(var(--s));opacity:0;animation-timing-function:steps(9,end)}}{pc(.02)}{{opacity:1;animation-timing-function:steps(9,end)}}'
            f'{pc(.36)}{{transform:rotate(var(--q,140deg)) scale(var(--e,12));opacity:1}}{pc(.38)},100%{{transform:rotate(var(--q,140deg)) scale(var(--e,12));opacity:0}}}}'
            f'.rg{{opacity:0;animation:rg {LOOP}s infinite both}}'
            # the aura flickers between two shapes the whole time; it only shows while its charge lets it
            '@keyframes fk{0%{opacity:1}50%,100%{opacity:0}}.fa{animation:fk .13s steps(1) infinite}.fb{animation:fk .13s steps(1) -.065s infinite}')

    shots = sorted(SCORE, key=lambda s: (ORDER[s[5]], s[0]))
    body, cam, flashes, front, dusk, muzz = '', '', '', '', '', ''
    recoil = {k: [] for k in where}
    for si, (beat, letter, side, vert, slope, kind) in enumerate(shots):
        bright, half, hold, kick, fsz, ch = KIND[kind]
        t = LEAD + beat * BEAT                       # when it fires, inside the loop
        delay = T0 + t
        ox, oy = where[letter]
        a = SLOPE[slope]
        deg = {('R', 'U'): -a, ('R', 'D'): a, ('L', 'U'): 180 + a, ('L', 'D'): 180 - a}[(side, vert)]
        ang = math.radians(deg)
        L = exit_length(ox, oy, ang) + 110
        tan = math.tan(math.radians(half))
        hw = lambda d: 3 + d * tan
        flip = math.cos(ang) < 0
        rot0 = R.randrange(4)
        cols = [dim(PRISM[(rot0 + i) % 4], bright) for i in range(4)]
        band = lambda f0, f1: (f'0,{hw(0) * f0:.2f} {L:.0f},{hw(L) * f0:.1f} {L:.0f},{hw(L) * f1:.1f} 0,{hw(0) * f1:.2f}')
        # the page's "down" in the ray's own axes: the shadow always falls the same way on screen
        sx_, sy_ = 5 * math.cos(-ang) - 8 * math.sin(-ang), 5 * math.sin(-ang) + 8 * math.cos(-ang)
        shift = R.randrange(6)
        ray = (f'<polygon points="{band(-1, 1)}" transform="translate({sx_:.1f} {sy_:.1f})" fill="#000" opacity=".5"/>'
               f'<polygon points="{band(-.76, .76)}" fill="#0b0524" opacity=".8"/>')
        for i in range(6):          # six flat steps to each edge, mirrored: a raster bar bent into a ray
            col = dim(SPECTRUM[(shift + i) % 6], bright)
            f0, f1 = 1 - i * .04, 1 - (i + 1) * .04
            ray += f'<polygon points="{band(-f0, -f1)}" fill="{col}"/><polygon points="{band(f1, f0)}" fill="{col}"/>'
        # the 1337s: one height, one axis, a diamond between them; the blast thumps each in turn
        d = 58.0
        while True:
            fi = R.randrange(len(FONTS))
            fw, fh = faces[fi]
            cap = hw(d) * .9
            for _ in range(3):
                w = fw / fh * cap
                cap = hw(d + w / 2) * .9
            w = fw / fh * cap
            if d + w > L - 30:
                break
            k = cap / fh
            fill = hsl(R.random(), R.uniform(.9, 1), R.uniform(.55, .68), bright)
            stroke = ''
            if R.random() < .55:
                sc = R.choice(['#000000', '#ffffff']) if R.random() < .35 else hsl(R.random(), R.uniform(.9, 1), R.uniform(.52, .68))
                stroke = f' stroke="{dim(sc, bright)}" stroke-width="{R.uniform(.08, .15) * fh:.1f}" paint-order="stroke" stroke-linejoin="round"'
            ray += (f'<g transform="translate({d + w / 2:.1f} 0)"><g class="th" style="animation-delay:{delay + .1 * d / L:.3f}s">'
                    f'<use href="#w{fi}" transform="{"rotate(180) " if flip else ""}scale({k:.4f})" fill="{fill}"{stroke}/></g></g>')
            gap = cap * .72
            q = cap * .13
            ray += f'<rect x="{d + w + gap / 2 - q:.1f}" y="{-q:.1f}" width="{2 * q:.1f}" height="{2 * q:.1f}" fill="{dim("#ffffff", bright)}" transform="rotate(45 {d + w + gap / 2:.1f} 0)"/>'
            d += w + gap
        ray += (f'<polygon class="a_{kind}" style="animation-delay:{delay:.3f}s" points="{band(-1, 1)}" fill="{VOID}"/>'
                f'<polygon class="w1" style="animation-delay:{delay:.3f}s" points="{band(-1.15, 1.15)}" fill="#fff"/>'
                f'<polygon class="w2" style="animation-delay:{delay:.3f}s" points="{band(-1, 1)}" fill="{YEL}"/>')
        # muzzle flash, frame by frame, as sprites: spark, burst, bigger burst, the ring it leaves, embers
        st = lambda cls, inner: f'<g class="{cls}" style="animation-delay:{delay:.3f}s">{inner}</g>'
        fc = [PRISM[(rot0 + i) % 4] for i in range(4)]
        ink = INK
        flash = ''.join(st(f'e{i}', f'<use href="#e{i}_{rot0}"/>') for i in range(1, 6))
        # ---- the charge
        c0 = delay - ch                               # when this shot starts to charge
        aura = (f'<g class="co_{kind}" style="animation-delay:{c0:.3f}s"><g transform="scale({PX * fsz:.2f})">'
                f'<use class="fa" href="#fa_{rot0}"/><use class="fb" href="#fb_{rot0}"/></g></g>')
        aim = (f'<line class="aim_{kind}" style="animation-delay:{c0:.3f}s" x1="46" y1="0" x2="{L:.0f}" y2="0" stroke="{fc[0]}" '
               f'stroke-width="{2.5 if kind == "heavy" else 1.8}" stroke-dasharray="14 9"/>')
        rings = ''
        n_r = 0 if kind == 'fan' else max(2, round(ch / .26))      # the volley gets one set of rings around the whole nick instead
        for i in range(n_r):
            start = c0 + ch - .38 - (n_r - 1 - i) * (ch - .42) / max(1, n_r - 1)
            rings += (f'<circle class="rg" style="--s:{(70 + 26 * i) * fsz:.0f};--q:{(-1) ** i * 140}deg;animation-delay:{start:.3f}s" r="1" fill="none" stroke="{fc[i % 4]}" '
                      f'stroke-width="{5 if kind == "heavy" else 3}" stroke-dasharray="{27 + 9 * i} {12 + 3 * i}" vector-effect="non-scaling-stroke" shape-rendering="crispEdges"/>')
        sparks = ''
        for _ in range(round(ch * (26 if kind == 'heavy' else 16))):
            sz = R.choice((1.5, 3, 3, 4.5)) * (1.5 if kind == 'heavy' else 1)
            sparks += (f'<g transform="rotate({R.uniform(0, 360):.0f})"><rect class="cv" style="--r:{R.uniform(70, 170) * fsz:.0f}px;animation-delay:{c0 + R.uniform(0, ch - .34):.3f}s" '
                       f'x="{-sz:.1f}" y="{-sz:.1f}" width="{2 * sz:.1f}" height="{2 * sz:.1f}" fill="{R.choice(fc + ["#ffffff"])}" shape-rendering="crispEdges"/></g>')
        front += f'<g transform="translate({ox:.1f} {oy:.1f})">{rings}{sparks}</g>'
        debris = ''
        for _ in range({'pair': 4, 'shot': 8, 'fan': 7, 'heavy': 14}[kind]):
            sz, da = R.choice((3, 3, 4.5, 6)) * fsz, R.uniform(-26, 26)
            debris += (f'<g transform="rotate({da:.0f})"><rect class="db" style="--d:{R.uniform(110, 260) * fsz:.0f}px;animation-delay:{delay + R.uniform(0, .04):.3f}s" '
                       f'x="{-sz:.1f}" y="{-sz:.1f}" width="{2 * sz:.1f}" height="{2 * sz:.1f}" fill="{R.choice(fc + ["#ffffff"])}" shape-rendering="crispEdges"/></g>')
        if kind == 'fan':     # in the volley a letter only sparks; the blast is one sprite behind the whole nick
            flash = st('e1', f'<use href="#e1_{rot0}"/>') + st('e2', f'<use href="#e2_{rot0}" transform="scale(.6)"/>')
        body += (f'<g class="ray{" fin" if kind == "fan" else ""}" transform="translate({ox:.1f} {oy:.1f}) rotate({deg})">'
                 f'<g class="s_{kind}" style="animation-delay:{delay:.3f}s">{ray}</g></g>')
        # the charge and the flash sit over the dimmed scene, right behind the letters, so they burn at full strength
        muzz += (f'<g transform="translate({ox:.1f} {oy:.1f}) rotate({deg})">{aim}{aura}'
                 f'<g transform="translate(26 0) scale({PX * fsz:.2f})">{flash}</g>{debris}</g>')
        recoil[letter].append((t, math.cos(ang), math.sin(ang), kick, ch))
        if kind == 'heavy':
            kx, ky = -math.cos(ang) * 13, -math.sin(ang) * 13
            sh = lambda k: f'translate({kx * k:.1f}px,{ky * k:.1f}px)'
            css += (f'@keyframes cam{si}{{0%,{pc(t - ch)}{{transform:none;animation-timing-function:cubic-bezier(.5,0,.9,.5)}}'
                    f'{pc(t - .08)}{{transform:translate({-kx * .25:.1f}px,{-ky * .25:.1f}px) scale(1.045)}}{pc(t - .01)}{{transform:translate({-kx * .25:.1f}px,{-ky * .25:.1f}px) scale(1.045)}}'
                    f'{pc(t + .04)}{{transform:{sh(1)} scale(1.02)}}{pc(t + .1)}{{transform:{sh(-.6)}}}{pc(t + .16)}{{transform:{sh(.42)}}}'
                    f'{pc(t + .22)}{{transform:{sh(-.26)}}}{pc(t + .29)}{{transform:{sh(.13)}}}{pc(t + .38)},100%{{transform:none}}}}'
                    f'.cam{si}{{animation:cam{si} {LOOP}s {T0}s infinite both;transform-origin:{ox:.0f}px {oy:.0f}px}}'
                    f'@keyframes dk{si}{{0%,{pc(t - ch)}{{opacity:0;animation-timing-function:ease-in}}{pc(t - .08)}{{opacity:.5}}{pc(t - .002)}{{opacity:.5}}{pc(t)},100%{{opacity:0}}}}'
                    f'.dk{si}{{animation:dk{si} {LOOP}s {T0}s infinite both}}')
            cam += f'cam{si} '
            dusk += f'<rect class="dk{si}" x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="#000"/>'
            flashes += f'<rect class="w1" style="animation-delay:{delay:.3f}s" width="{W}" height="{H}" fill="#fff" fill-opacity=".42"/>'

    # ---- the volley: one push in, a white frame, the logo splits into its colours
    tf = LEAD + FAN_BEAT * BEAT
    fch, fhold = KIND['fan'][5], KIND['fan'][2]
    css += (f'@keyframes camF{{0%,{pc(tf - fch)}{{transform:none;animation-timing-function:cubic-bezier(.5,0,.9,.5)}}{pc(tf - .08)}{{transform:scale(1.06)}}{pc(tf - .01)}{{transform:scale(1.06)}}'
            f'{pc(tf + .05)}{{transform:scale(1.12)}}{pc(tf + .12)}{{transform:scale(.97) translate(0,5px)}}{pc(tf + .2)}{{transform:scale(1.03) translate(0,-3px)}}'
            f'{pc(tf + .3)}{{transform:scale(.995)}}{pc(tf + .5)}{{transform:scale(1.015)}}{pc(tf + fhold)}{{transform:scale(1.03)}}{pc(tf + fhold + .25)},100%{{transform:none}}}}'
            f'.camF{{animation:camF {LOOP}s {T0}s infinite both;transform-origin:{W / 2}px {BASE - FS * .36:.0f}px}}'
            f'@keyframes dkF{{0%,{pc(tf - fch)}{{opacity:0;animation-timing-function:ease-in}}{pc(tf - .08)}{{opacity:.62}}{pc(tf - .002)}{{opacity:.62}}{pc(tf)},100%{{opacity:0}}}}'
            f'.dkF{{animation:dkF {LOOP}s {T0}s infinite both}}')
    dusk += f'<rect class="dkF" x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="#000"/>'
    ncx, ncy, ink = W / 2, BASE - FS * .36, '#07001a'
    fd = T0 + tf
    stF = lambda cls, inner, dl=0.0: f'<g class="{cls}" style="animation-delay:{fd + dl:.3f}s">{inner}</g>'
    ringF = ''.join(
        f'<ellipse class="rg" style="--s:{430 + 70 * i};--e:60;--q:0deg;animation-delay:{fd - .38 - (4 - i) * (fch - .42) / 4:.3f}s" rx="1" ry=".42" fill="none" '
        f'stroke="{PRISM[i % 4]}" stroke-width="{3 + (i == 4) * 2}" stroke-dasharray="{40 + 14 * i} {18 + 5 * i}" vector-effect="non-scaling-stroke"/>' for i in range(5))
    front += f'<g transform="translate({ncx:.0f} {ncy:.0f})">{ringF}</g>'
    muzz += (f'<g transform="translate({ncx:.0f} {ncy:.0f}) scale({PX})">'
             + ''.join(stF(f'e{i}', f'<use href="#F{i}"/>') for i in range(1, 6)) + '</g>')
    # ---- every letter kicks back from its own shots
    for kind, hits in recoil.items():
        kf, seen = [(0, 'none')], set()
        for t, cx_, sy__, kick, ch in sorted(hits):
            if round(t, 3) in seen:       # two rays from one letter at once: one charge, one kick
                continue
            seen.add(round(t, 3))
            kf.append((t - ch, 'none'))
            tt = t - ch + .05
            while tt < t - .1:            # the shake builds
                pr = (tt - (t - ch)) / ch
                amp = .6 + 5.5 * pr * pr
                kf.append((tt, f'translate({R.uniform(-amp, amp):.1f}px,{R.uniform(-amp, amp):.1f}px) rotate({R.uniform(-1, 1) * (1 + 5 * pr):.1f}deg) scale({1 + .2 * pr:.3f})'))
                tt += .045
            sg = R.choice((-1, 1))
            kf += [(t - .09, f'translate({cx_ * 5:.1f}px,{sy__ * 5:.1f}px) scale(1.26,.8)'),      # stillness, leaning into it
                   (t - .01, f'translate({cx_ * 6:.1f}px,{sy__ * 6:.1f}px) scale(1.28,.78)'),
                   (t + .04, f'translate({-cx_ * kick:.1f}px,{-sy__ * kick:.1f}px) scale(.82,1.2) rotate({sg * kick * .5:.1f}deg)'),
                   (t + .12, f'translate({cx_ * kick * .4:.1f}px,{sy__ * kick * .4:.1f}px) scale(1.08,.94) rotate({-sg * kick * .25:.1f}deg)'),
                   (t + .21, f'translate({-cx_ * kick * .18:.1f}px,{-sy__ * kick * .18:.1f}px) scale(.97,1.03)'),
                   (t + .32, 'none')]
        kf.append((LOOP, 'none'))
        css += (f'@keyframes y{kind}{{' + ''.join(f'{pc(tt)}{{transform:{v}}}' for tt, v in kf) + '}'
                f'.x{kind}{{animation:y{kind} {LOOP}s {T0}s linear infinite both}}')
    # the old logo loop is replaced by the score: no idle hopping, the split and the glow answer the volley
    css += ('.J,#punch{animation:none}'
            f'.gl{{opacity:0;animation:rgbF {LOOP}s steps(1) {T0}s infinite}}.gl.c{{animation-name:rgbF2}}'
            f'@keyframes rgbF{{0%,{pc(tf)},{pc(tf + .3)},100%{{opacity:0;transform:none}}{pc(tf + .02)}{{opacity:.9;transform:translate(-12px,3px)}}'
            f'{pc(tf + .1)}{{opacity:.9;transform:translate(8px,-4px)}}{pc(tf + .2)}{{opacity:.7;transform:translate(-4px,0)}}}}'
            f'@keyframes rgbF2{{0%,{pc(tf)},{pc(tf + .3)},100%{{opacity:0;transform:none}}{pc(tf + .02)}{{opacity:.9;transform:translate(12px,-3px)}}'
            f'{pc(tf + .1)}{{opacity:.9;transform:translate(-8px,4px)}}{pc(tf + .2)}{{opacity:.7;transform:translate(4px,0)}}}}'
            '.flash{animation:fl .5s ease-out 1.35s forwards}'
            f'.glow{{animation:gwF {LOOP}s ease-out {T0}s infinite}}'
            f'@keyframes gwF{{0%,{pc(tf)},100%{{opacity:.35;transform:scale(1)}}{pc(tf + .08)}{{opacity:.95;transform:scale(1.3)}}{pc(tf + 1.4)}{{opacity:.35;transform:scale(1)}}}}'
            '[class^="dk"]{opacity:0}'
            '@media (prefers-reduced-motion:reduce){.ray:not(.fin),[class^="co_"]{display:none}}')

    # ---- kill feed, the way CS 1.6 reported it: who, with what, whom; a line per shot, gone a few seconds later
    css += frame('kf', 0, 2.7)
    tah = f'{WIN}/tahomabd.ttf'
    events = {}
    for beat, letter, side, vert, slope, kind in SCORE:
        key = FAN_BEAT if kind == 'fan' else beat
        events.setdefault(key, [kind, 0])[1] += 1
    feed = ''
    for row, (beat, (kind, n)) in enumerate(sorted(events.items())):
        y = 25 + (row % 4) * 17
        icon = {'heavy': SNIPER, 'fan': BLAST}.get(kind, RIFLE)
        whom = '1337' + (f' x{n}' if n > 1 else '')
        d2, w2 = run_path(tah, whom, 12, 0, 0)
        d1, w1 = run_path(tah, 'DverkaSK', 12, 0, 0)
        wi = len(icon[0]) * 2
        x2 = W - 14 - w2
        xi = x2 - 9 - wi
        x1 = xi - 9 - w1
        line = ''
        for dx, dy, cols3 in ((1, 1, ('#000', '#000', '#000')), (0, 0, ('#a8d4ff', '#ffb400', '#ff5a4f'))):
            line += (f'<path d="{d1}" transform="translate({x1 + dx:.1f} {y + dy})" fill="{cols3[0]}"/>'
                     f'<path d="{dots(icon, round(xi) + dx, y - 6 - len(icon) + dy)}" fill="{cols3[1]}"/>'
                     f'<path d="{d2}" transform="translate({x2 + dx:.1f} {y + dy})" fill="{cols3[2]}"/>')
        feed += f'<g class="kf" style="animation-delay:{T0 + LEAD + beat * BEAT:.3f}s">{line}</g>'

    # the monitor's hit counter, as on the site
    hd, hwid = gen.text('pix', 'hits 001337', 8, 18, 27)
    hud = f'<rect x="12" y="13" width="{hwid + 12:.0f}" height="18" fill="#000" opacity=".55"/><path d="{hd}" fill="{LIME}"/>'
    cy = BASE - FS * .36
    scene = (gen2.stars(H) + body
             + f'<ellipse cx="{W / 2:.0f}" cy="{cy:.0f}" rx="{lw * .58:.0f}" ry="{FS * .72:.0f}" fill="url(#halo)"/>' + dusk + muzz + logo + front)
    for c in cam.split():
        scene = f'<g class="{c}">{scene}</g>'
    scene = f'<g class="camF">{scene}</g>{hud}{feed}{flashes}<rect width="{W}" height="{H}" fill="url(#scan)"/>'
    return gen2.svg(H, defs, css, scene), [round(T0 + LEAD + s[0] * BEAT, 2) for s in SCORE]


if __name__ == '__main__':
    svg, fired = build()
    out = os.path.join(HERE, 'header.svg')
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(svg)
    print(out, len(svg) // 1024, 'KB;', len(fired), 'shots per', LOOP, 's loop; first at', fired[0])
