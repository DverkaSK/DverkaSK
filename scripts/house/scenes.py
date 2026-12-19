"""The floors of the koloboks' house. Every scene is their place first; the numbers are things in it."""
import base64
import colorsys
import io
import random
import time

from PIL import Image

import parts as P
from stack import AFTER_2026
from kit import FS, S, Card, hexc, image, logo, pixel_image, rect, text
from parts import INK, WOOD, WOOD_DK, WOOD_HI, WOOD_LO
from pix import lit, mix, png_uri

LW = 279  # canvas width: 837 screen pixels

# every name shown needs a logo in icons/
ICONS = {
    'Java': 'java.svg', 'SQL': 'sql.svg', 'YAML': 'yaml.svg', 'XML': 'xml.svg', 'Markdown': 'markdown.svg',
    'Groovy': 'groovy.png', 'JSON': 'json.svg', 'Python': 'python.svg', 'Kotlin': 'kotlin.svg', 'Go': 'go.svg',
    'TypeScript': 'typescript.svg', 'JavaScript': 'javascript.svg', 'HTML': 'html5.svg', 'CSS': 'css3.svg',
    'Bash': 'bash.svg', 'Gradle': 'gradle.svg', 'Docker': 'docker.svg',
    'IntelliJ IDEA': 'intellij.svg', 'Claude Code': 'claude.svg', 'GoLand': 'goland.svg', 'DataGrip': 'datagrip.svg',
    'VS Code': 'vscode.svg', 'PyCharm': 'pycharm.svg', 'CLion': 'clion.svg', 'RustRover': 'rustrover.svg',
    'Warp': 'warp.svg', 'Eclipse': 'eclipse.svg',
    'Claude': 'claude.svg', 'Opus': 'claude.svg', 'Sonnet': 'claude.svg', 'Haiku': 'claude.svg', 'Fable': 'claude.svg',
    'Mythos': 'claude.svg', 'GPT': 'openai.svg', 'Gemini': 'gemini.svg', 'DeepSeek': 'deepseek.svg', 'Grok': 'grok.svg',
    'Qwen': 'qwen.svg', 'Kimi': 'kimi.svg', 'OpenCode': 'opencode.svg', 'Opencode-Cli': 'opencode.svg',
}
MODEL_LAB = {'Claude': 'Anthropic', 'Opus': 'Anthropic', 'Sonnet': 'Anthropic', 'Haiku': 'Anthropic', 'Fable': 'Anthropic',
             'Mythos': 'Anthropic', 'GPT': 'OpenAI', 'Gemini': 'Google', 'DeepSeek': 'DeepSeek', 'Grok': 'xAI', 'Qwen': 'Alibaba'}


def hrs(seconds):
    return f'{seconds / 3600:,.0f}h' if seconds >= 3600 else f'{seconds / 60:.0f}m'


def short(n):
    if n >= 1_000_000:
        return f'{n / 1_000_000:.1f}M'.replace('.0M', 'M')
    if n >= 1_000:
        return f'{n / 1_000:.1f}K'.replace('.0K', 'K')
    return str(n)


def pct(share):
    return '<1%' if share < .01 else f'{share * 100:.0f}%'


def tile_logo(name, x, y, size=22):
    """Logo on a small light tile, so dark marks stay visible on dark boards and screens."""
    f = ICONS.get(name)
    out = rect(x + 2, y, size - 4, size, "#f1ede4") + rect(x, y + 2, size, size - 4, "#f1ede4")
    if f:
        return out + logo(f, x + 3, y + 3, size - 6)
    print(f'warning: no logo for {name}, add one to icons/ and scenes.ICONS')
    return out + text(x + size // 2 + 1, y + size - 3, name[:1].upper(), "#3a3a3a", anchor="middle")


def fit(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip(" -,") + "…"


def toplist(card, x, y, w, rows, fg, dim, pitch=25):
    """rows: (name, value, share 0..1). Logo, name, value and its share of the total, one row each."""
    for i, (name, value, share) in enumerate(rows):
        yy = y + i * pitch
        card.over.append(tile_logo(name, x, yy - 19))
        card.over.append(text(x + 30, yy, fit(name, (w - 30 - 64 - len(value) * FS - 8) // FS), fg))
        card.over.append(text(x + w - 64, yy, value, fg, anchor="end"))
        card.over.append(text(x + w, yy, pct(share), dim, anchor="end"))


def stats_block(card, tx, top, tw, title, hero, sub1, sub2, rows, more, fg, dim, accent):
    """The same readable block on every board: caption, the big total, the top rows, what is left."""
    card.over.append(text(tx, top + 26, title, dim))
    card.over.append(text(tx - 2, top + 72, hero, accent, 32))
    hx_ = tx + len(hero) * 32 + 12
    card.over.append(text(hx_, top + 54, sub1, dim))
    card.over.append(text(hx_, top + 72, sub2, fg))
    card.over.append(rect(tx, top + 82, tw, 2, dim, ' fill-opacity=".5"'))
    toplist(card, tx, top + 110, tw, rows, fg, dim)
    if more:
        card.over.append(text(tx, top + 110 + len(rows) * 25 + 2, more, dim))


def room(card, floor_y, ground=0, date=None):
    cv = card.cv
    card.ambient = P.ambient(card.dark)
    x0, y0, w, h = P.shell(card, ground, date)
    card.riser = lambda: P.riser(cv, x0 + w - 4, y0, cv.h - ground - P.SLAB - y0)
    return cv, x0, y0, w, floor_y


# ---------- the classroom (languages)

BOOK_COLOURS = ((176, 114, 25), (227, 76, 38), (203, 23, 30), (0, 96, 172), (65, 131, 196), (241, 224, 90),
                (53, 114, 165), (169, 123, 255), (0, 173, 216), (49, 120, 198), (137, 224, 81), (86, 61, 124))


def languages(items, date, dark):
    """items: [(name, seconds)] sorted by time. The teacher has the totals on the blackboard and stands on
    a pile of books, one per language, as thick as the time spent in it."""
    card = Card(LW, 140, "Languages", dark)
    cv, x0, y0, w, floor_y = room(card, 110)
    P.stripes(cv, x0, y0, w, 66, (238, 226, 200), (232, 218, 188), 10, 4)
    cv.rect(x0, 68, w, floor_y - 68, (124, 164, 138))
    cv.rect(x0, 68, w, 1, (88, 124, 104))
    cv.rect(x0, 69, w, 1, (150, 186, 160))
    P.baseboard(cv, x0, floor_y - 3, w)
    P.planks(cv, x0, floor_y, w, cv.h - P.SLAB - floor_y, (186, 132, 84))
    card.riser()

    bx, by, bw, bh = 11, 6, 170, 100
    cv.shade(bx + 2, by + 3, bw, bh + 2, .82)
    cv.box(bx, by, bw, bh, WOOD, INK, WOOD_HI, WOOD_LO)
    board = (44, 84, 72)
    cv.rect(bx + 3, by + 3, bw - 6, bh - 6, INK)
    cv.rect(bx + 4, by + 4, bw - 8, bh - 8, board, 160)
    rnd = random.Random(7)
    for _ in range(70):  # wiped chalk
        sx, sy = rnd.randrange(bx + 6, bx + bw - 16), rnd.randrange(by + 6, by + bh - 6)
        cv.rect(sx, sy, rnd.randrange(3, 10), 1, lit(board, .06), 160)
    doodle = ("..#####..", ".#.....#.", "#..#.#..#", "#.......#", "#.#...#.#", "#..###..#", ".#.....#.", "..#####..")
    cv.art(doodle, {"#": (150, 184, 166)}, bx + bw - 18, by + bh - 16, glow=160)   # somebody drew the teacher
    cv.box(bx - 1, by + bh, bw + 2, 3, WOOD, INK, WOOD_HI, WOOD_LO)
    cv.rect(bx + 20, by + bh - 1, 4, 1, (250, 250, 244))
    cv.rect(bx + 27, by + bh - 1, 3, 1, (250, 190, 200))
    cv.box(bx + bw - 22, by + bh - 3, 9, 3, (150, 110, 80), INK)
    cv.rect(bx + bw - 21, by + bh - 1, 7, 1, (90, 90, 96))

    total = sum(v for _, v in items) or 1
    shown = 6
    rest = items[shown:]
    stats_block(card, (bx + 9) * S, (by + 4) * S, (bw - 18) * S, "LANGUAGES · ALL TIME", f"{total / 3600:,.0f}h",
                "across", f"{len(items)} languages", [(n, hrs(v), v / total) for n, v in items[:shown]],
                f"+ {len(rest)} more · {hrs(sum(v for _, v in rest))}" if rest else "", "#f6f2e6", "#a8c8b6", "#ffe69a")

    # the top language hangs where portraits of great people hang
    if items:
        cv.shade(188, 13, 22, 26, .85)
        P.picture(cv, 186, 10, 22, 24, (244, 240, 230), (150, 104, 60))
        card.over.append(logo(ICONS.get(items[0][0], 'java.svg'), 190 * S, 14 * S, 14 * S))

    P.window(card, 236, 14, 30, 38, date, seed=11, plant=True)
    P.ceiling_lamp(card, 220, 30, power=.9, radius=130)
    desk_y = 96
    P.table(card.front, 224, desk_y, 46, 26, (196, 146, 92))
    cv.shade_ellipse(247, 123, 24, 3, .8)
    card.kolobok("lazy2", 248, desk_y)

    # the pile of books: one per language, as thick as its hours (never thinner than a pamphlet)
    px_, base = 188, 127
    cv.shade_ellipse(px_ + 13, base, 18, 3, .7)
    hs = [max(2, round(27 * v / total)) for _, v in items[:shown]]
    y = base
    for i, hgt in reversed(list(enumerate(hs))):
        col = BOOK_COLOURS[i % len(BOOK_COLOURS)]
        bwid = 22 + (i * 7) % 5
        bx0 = px_ + 13 - bwid // 2 + (i % 2)
        y -= hgt
        cv.rect(bx0, y, bwid, hgt, INK)
        cv.rect(bx0 + 1, y, bwid - 2, hgt - 1, col)
        cv.rect(bx0 + 1, y, bwid - 2, 1, lit(col, .3))
        if hgt >= 6:
            cv.rect(bx0 + 3, y + 2, bwid - 7, 1, lit(col, .45))
            cv.rect(bx0 + 3, y + hgt - 3, bwid - 7, 1, lit(col, -.3))
            cv.rect(bx0 + 5, y + hgt // 2 - 1, bwid - 11, 2, lit(col, .6))
        cv.rect(bx0 + bwid - 3, y + 1, 2, max(1, hgt - 2), (240, 234, 220))
    card.kolobok("umnik", px_ + 13, y)
    if dark:
        card.light(96, 6, 120, P.WARM, .32, sx=1.8)
    return card.svg()


# ---------- the workshop (editors and tools)

TOOLS = {
    "hammer": (("hhhhhhhh..", "hHHHHHHh..", "hhhhhhhh..", "...ww.....", "...wW.....", "...ww.....", "...wW.....", "...ww.....",
                "...wW.....", "...ww.....", "...ww....."), {"h": (96, 102, 116), "H": (150, 158, 172), "w": (176, 122, 74), "W": (204, 152, 98)}),
    "wrench": (("s..s", "s..s", "ssss", ".ss.", ".sS.", ".ss.", ".sS.", ".ss.", ".sS.", "ssss", "s..s", "s..s"),
               {"s": (150, 158, 172), "S": (198, 204, 214)}),
    "driver": ((".rr.", ".rR.", ".rr.", ".rR.", ".rr.", "..s.", "..s.", "..s.", "..s.", "..s.", "..s."),
               {"s": (160, 168, 180), "r": (214, 70, 60), "R": (240, 120, 104)}),
    "saw": (("ww...........", "wWssssssssss.", "wWsSSSSSSss..", "ww.s.s.s.s...",),
            {"s": (176, 184, 196), "S": (214, 220, 228), "w": (138, 90, 54), "W": (176, 122, 74)}),
    "pliers": (("r..r", "r..r", "r..r", ".rr.", ".ss.", "s..s", "s..s"), {"s": (150, 158, 172), "r": (60, 110, 190)}),
}


def mini_house(cv, x, y, dark):
    """The painter's canvas: this very house, 13 x 17."""
    cv.box(x, y, 13, 17, (246, 240, 226), INK, glow=120)
    sky = (30, 40, 80) if dark else (170, 210, 240)
    cv.rect(x + 1, y + 1, 11, 15, sky, 120)
    cv.rect(x + 4, y + 3, 5, 1, (104, 112, 138), 120)
    cv.rect(x + 3, y + 4, 7, 2, (126, 88, 62), 120)
    for i, col in enumerate(((44, 84, 72), (34, 74, 138), (214, 170, 150), (200, 170, 200), (104, 152, 150))):
        cv.rect(x + 2, y + 6 + i * 2, 9, 2, P.BRICK, 120)
        cv.rect(x + 3, y + 6 + i * 2, 7, 1, (250, 214, 130) if dark else col, 120)
    cv.rect(x + 1, y + 15, 11, 1, P.SNOW, 120)


def editors(items, date, dark, week_hours=0):
    """items: [(name, seconds)] sorted by time. A blueprint of the tools on the wall; the tools get used below."""
    card = Card(LW, 140, "Editors & Tools", dark)
    cv, x0, y0, w, floor_y = room(card, 110)
    P.dots(cv, x0, y0, w, 68, (226, 214, 198), (208, 194, 176), 10, "dot")
    for i, xx in enumerate(range(x0, x0 + w, 6)):
        tone = lit((158, 112, 74), (0, .05, -.04)[i % 3])
        cv.rect(xx, 68, 6, floor_y - 68, tone)
        cv.rect(xx + 5, 68, 1, floor_y - 68, lit(tone, -.25))
    cv.rect(x0, 66, w, 3, WOOD_LO)
    cv.rect(x0, 66, w, 1, WOOD_HI)
    P.baseboard(cv, x0, floor_y - 3, w, WOOD_DK)
    P.tiles(cv, x0, floor_y, w, cv.h - P.SLAB - floor_y, (150, 138, 126), (136, 124, 114), 10)
    card.riser()

    # the blueprint
    bx, by, bw, bh = 106, 6, 163, 100
    paper, line = (34, 74, 138), (58, 102, 168)
    cv.shade(bx + 2, by + 2, bw, bh + 1, .82)
    cv.rect(bx, by, bw, bh, INK)
    cv.rect(bx + 1, by + 1, bw - 2, bh - 2, paper, 160)
    for xx in range(bx + 9, bx + bw - 2, 8):
        cv.rect(xx, by + 1, 1, bh - 2, lit(paper, .06), 160)
    for yy in range(by + 9, by + bh - 2, 8):
        cv.rect(bx + 1, yy, bw - 2, 1, lit(paper, .06), 160)
    for a, b, c, d in ((bx + 3, by + 3, bw - 6, 1), (bx + 3, by + bh - 4, bw - 6, 1), (bx + 3, by + 3, 1, bh - 6), (bx + bw - 4, by + 3, 1, bh - 6)):
        cv.rect(a, b, c, d, line, 160)
    for tx_, ty_ in ((bx - 1, by - 1), (bx + bw - 5, by - 1), (bx - 1, by + bh - 3), (bx + bw - 5, by + bh - 3)):
        cv.rect(tx_, ty_, 6, 4, (236, 226, 190))
        cv.rect(tx_, ty_ + 3, 6, 1, (200, 190, 150))

    total = sum(v for _, v in items) or 1
    shown = 6
    rest = items[shown:]
    stats_block(card, (bx + 8) * S, (by + 4) * S, (bw - 16) * S, "EDITORS & TOOLS · ALL TIME", f"{total / 3600:,.0f}h",
                "in", f"{len(items)} tools", [(n, hrs(v), v / total) for n, v in items[:shown]],
                f"+ {len(rest)} more · {hrs(sum(v for _, v in rest))}" if rest else "", "#f2f6ff", "#9fc0ee", "#ffffff")

    # pegboard with real tools
    gx, gy, gw, gh = 36, 10, 64, 44
    cv.shade(gx + 2, gy + 2, gw, gh, .85)
    cv.box(gx, gy, gw, gh, (208, 174, 126), INK, (226, 196, 150), (176, 142, 100))
    for yy in range(gy + 4, gy + gh - 2, 4):
        for xx in range(gx + 4, gx + gw - 2, 4):
            cv.px(xx, yy, (160, 126, 88))
    for name, tx_, ty_ in (("hammer", gx + 5, gy + 6), ("wrench", gx + 19, gy + 6), ("driver", gx + 27, gy + 6), ("saw", gx + 35, gy + 8),
                           ("pliers", gx + 37, gy + 18), ("driver", gx + 46, gy + 18), ("wrench", gx + 54, gy + 17)):
        rows, pal = TOOLS[name]
        cv.shade(tx_ + 1, ty_ + 1, len(rows[0]), len(rows), .8)
        cv.art(rows, pal, tx_, ty_)
        cv.px(tx_ + len(rows[0]) // 2, ty_ - 1, INK)
    cv.ellipse(gx + 12, gy + 31, 5, 5, (196, 120, 60))                                 # a coil of wire
    cv.ellipse(gx + 12, gy + 31, 3, 3, (208, 174, 126))
    cv.box(gx + 22, gy + 28, 9, 9, (240, 236, 226), INK)                               # this year's calendar leaf
    cv.rect(gx + 23, gy + 29, 7, 2, (214, 70, 60))
    card.over.append(text((gx + 26) * S + 2, (gy + 36) * S, str(date.day), "#3a2a24", 8, "middle"))

    # workbench: the one who works
    bench_y = 92
    front = card.front
    cv.shade_ellipse(70, 127, 34, 3, .75)
    cv.box(46, 110, 22, 14, (200, 70, 60), INK, (230, 110, 96), (150, 48, 44))   # toolbox under the bench
    cv.rect(53, 108, 8, 2, INK)
    cv.rect(47, 116, 20, 1, (150, 48, 44))
    cv.rect(56, 115, 3, 3, (240, 210, 110))
    P.table(cv, 38, bench_y, 64, 34, (188, 138, 86), WOOD_LO, 4)
    cv.box(84, bench_y - 9, 12, 9, (120, 126, 138), INK, (160, 166, 178))          # vise
    cv.rect(88, bench_y - 12, 4, 3, INK)
    cv.rect(80, bench_y - 6, 5, 2, INK)
    P.mug(card, 43, bench_y, (240, 236, 226))
    card.kolobok("gamer1", 66, bench_y + 1)
    # ... and the one who has been debugging since morning
    for yy in range(y0, floor_y + 17, 3):                                              # the wall that takes it
        cv.rect(x0 + 1, yy, 5, 2, (214, 96, 52) if (yy // 3) % 2 else (198, 84, 46))
        cv.rect(x0 + 1, yy + 2, 5, 1, (140, 54, 32))
    cv.rect(x0 + 6, y0, 1, floor_y + 17 - y0, INK)
    if week_hours >= WEEK_GOAL_H:        # a week over forty hours: head against the wall
        card.kolobok("dash1", left=6, base=127)
        cv.shade_ellipse(38, 127, 16, 2, .78)
    else:
        card.kolobok("whistle", 24, 127)
        cv.shade_ellipse(24, 127, 12, 2, .78)
    card.kolobok("paint", 240, 134)
    cv.shade_ellipse(242, 134, 16, 2, .78)
    mini_house(card.front, 212, 109, dark)
    P.ceiling_lamp(card, 24, 20, (120, 150, 160), power=.85, radius=110)
    if dark:
        card.light(190, 4, 130, P.WARM, .34, sx=1.7)
        card.light(70, 60, 60, P.WARM, .3)
    return card.svg()


# ---------- the living room (AI coding this week, and the stack after 2026)

WEEK_GOAL_H, DAY_GOAL_H = 40, 8


def living_room(ai, human, daily, date, dark):
    """daily: [(date, seconds)] of the last 7 days. The koloboks watch the week on TV with popcorn;
    over the sofa hang the portraits of the stack after 2026."""
    card = Card(LW, 146, "AI Coding", dark)
    cv, x0, y0, w, floor_y = room(card, 114)
    P.dots(cv, x0, y0, w, floor_y - y0, (214, 170, 150), (196, 146, 130), 10)
    P.baseboard(cv, x0, floor_y - 3, w)
    P.planks(cv, x0, floor_y, w, cv.h - P.SLAB - floor_y, (170, 116, 76))
    card.riser()
    # carpet
    cv.rect(150, 124, 122, 14, INK)
    cv.rect(151, 125, 120, 12, (156, 60, 66))
    cv.rect(153, 127, 116, 8, (196, 96, 84))
    for xx in range(156, 268, 8):
        cv.art((".#.", "#.#", ".#."), {"#": (240, 208, 140)}, xx, 129)

    # the TV
    tx_, ty_, tw_, th_ = 10, 10, 168, 100
    sx, sy, sw, sh = 17, 16, 136, 88
    cv.shade_ellipse(tx_ + tw_ // 2, 121, 84, 4, .7)
    for lx in (tx_ + 10, tx_ + tw_ - 14):
        cv.rect(lx, ty_ + th_, 4, 9, INK)
        cv.rect(lx + 1, ty_ + th_, 2, 8, WOOD_LO)
    cv.box(tx_, ty_, tw_, th_, (150, 96, 58), INK, (184, 128, 82), (108, 66, 40))
    cv.rect(tx_ + 2, ty_ + 2, tw_ - 4, 2, (170, 114, 70))
    cv.box(sx - 3, sy - 3, sw + 6, sh + 6, (58, 50, 52), INK, (84, 76, 78), (36, 30, 34))
    screen = (12, 17, 36)
    cv.rect(sx, sy, sw, sh, screen, 255)
    for cx_, cy_ in ((sx, sy), (sx + sw - 2, sy), (sx, sy + sh - 2), (sx + sw - 2, sy + sh - 2)):  # round tube corners
        cv.rect(cx_, cy_, 2, 2, (58, 50, 52))
    cv.px(sx + 1, sy + 1, screen, 255), cv.px(sx + sw - 2, sy + 1, screen, 255)
    cv.px(sx + 1, sy + sh - 2, screen, 255), cv.px(sx + sw - 2, sy + sh - 2, screen, 255)
    px_ = sx + sw + 5
    for yy in range(ty_ + 8, ty_ + 50, 3):
        cv.rect(px_, yy, 14, 1, (96, 58, 36))
        cv.rect(px_, yy + 1, 14, 1, (176, 120, 76))
    for i, yy in enumerate((ty_ + 58, ty_ + 72)):
        cv.ellipse(px_ + 7, yy + 4, 5, 5, INK)
        cv.ellipse(px_ + 7, yy + 4, 4, 4, (206, 198, 184))
        cv.rect(px_ + 7, yy + 1, 1, 4, INK)
    cv.rect(px_ + 3, ty_ + 88, 3, 3, (120, 220, 130), 255)
    cv.line(tx_ + 70, ty_, tx_ + 52, y0 + 1, INK)
    cv.line(tx_ + 76, ty_, tx_ + 96, y0 + 1, INK)
    cv.box(tx_ + 68, ty_ - 3, 11, 3, (90, 84, 88), INK)

    # on air
    fg, dim, c_ai, c_me, hot = "#eef2ff", "#8494c4", "#ffa25e", "#74d6ff", "#ff7a9a"
    X, Y = sx * S + 12, sy * S
    inner = sw * S - 24
    total = ai + human
    week_h = sum(sec for _, sec in daily) / 3600
    if daily:
        d0, d1 = (time.strptime(daily[k][0], '%Y-%m-%d') for k in (0, -1))
        fmt = lambda d: f'{time.strftime("%b", d).upper()} {d.tm_mday}'
        span = fmt(d0) + '–' + (str(d1.tm_mday) if d0.tm_mon == d1.tm_mon else fmt(d1))
    else:
        span = 'LAST 7 DAYS'
    o = card.over
    o.append(text(X, Y + 28, "AI CODING", c_ai))
    o.append(text(X + inner, Y + 28, span, dim, anchor="end"))
    o.append(rect(X, Y + 38, inner, 2, dim, ' fill-opacity=".5"'))
    share = ai / total if total else 0
    o.append(text(X - 3, Y + 100, f"{share * 100:.0f}%", fg, 48))
    for i, line_ in enumerate(("of changed", "lines are", "by AI")):
        o.append(text(X, Y + 126 + i * 20, line_, dim if i < 2 else c_ai))
    for i, (col, label, value) in enumerate(((c_ai, "AI", short(ai)), (c_me, "me", short(human)))):
        yy = Y + 200 + i * 24
        o.append(rect(X, yy - 14, 12, 12, col))
        o.append(text(X + 20, yy, label, dim))
        o.append(text(X + 164, yy, value, fg, anchor="end"))
    # the week: one lamp per hour, a working day of 8 in blue, everything over it in red
    wx = X + 184
    o.append(text(wx, Y + 62, "THIS WEEK", dim))
    o.append(text(X + inner, Y + 62, f"{week_h:.0f}h", fg, anchor="end"))
    for i, (day, sec) in enumerate(daily[-7:]):
        yy = Y + 88 + i * 24
        hh = sec / 3600
        o.append(text(wx, yy, time.strftime("%a", time.strptime(day, "%Y-%m-%d")).upper(), dim))
        n = min(16, round(hh))
        segs = "".join(rect(wx + 58 + k * 4, yy - 13, 3, 12, (c_me if k < DAY_GOAL_H else hot) if k < n else "#27304f")
                       for k in range(16))
        o.append(segs)
        o.append(text(X + inner, yy, f"{hh:.1f}h" if hh < 10 else f"{hh:.0f}h", fg, anchor="end"))
    # glass: scanlines and a slow roll bar
    o.append("".join(rect(sx * S, yy, sw * S, 1, "#000", ' fill-opacity=".16"') for yy in range(sy * S, (sy + sh) * S, 3)))
    k = card.key("tv")
    card.defs.append(f'<clipPath id="{k}"><rect x="{sx * S}" y="{sy * S}" width="{sw * S}" height="{sh * S}"/></clipPath>')
    card.css.append(f".{k} {{ animation: {k} 7s linear infinite; }} @keyframes {k} {{ from {{ transform: translateY(-40px); }} "
                    f"to {{ transform: translateY({sh * S + 40}px); }} }}")
    o.append(f'<g clip-path="url(#{k})"><rect class="{k}" x="{sx * S}" y="{sy * S}" width="{sw * S}" height="24" fill="#fff" fill-opacity=".035"/></g>')

    # the stack after 2026 as family portraits
    fx, fy = 184, 24
    o.append(text((fx + 44) * S, 34, "MY STACK", "#5a3b34" if not dark else "#f0d6b4", anchor="middle"))
    o.append(text((fx + 44) * S, 54, "AFTER 2026", "#5a3b34" if not dark else "#f0d6b4", anchor="middle"))
    for i, (name, file) in enumerate(AFTER_2026):
        r, c = divmod(i, 6)
        px0 = fx + c * 15 + (7 if r else 0)
        py0 = fy + r * 16
        cv.shade(px0 + 1, py0 + 1, 13, 13, .82)
        P.picture(cv, px0, py0, 13, 13, (246, 242, 232), ((150, 104, 60), (196, 160, 90), (110, 76, 50))[i % 3])
        o.append(logo(file, px0 * S + 7, py0 * S + 7, 25))

    # the sofa and the audience
    sofa, sofa_hi, sofa_lo = (92, 128, 150), (124, 160, 180), (62, 92, 114)
    sx0, sw0, seat = 182, 90, 104
    cv.shade_ellipse(sx0 + sw0 // 2, 127, 48, 4, .72)
    cv.box(sx0 + 4, seat - 20, sw0 - 8, 26, sofa, INK, sofa_hi, sofa_lo)           # back
    for xx in (sx0 + 32, sx0 + 58):
        cv.rect(xx, seat - 18, 1, 18, sofa_lo)
    front = card.front
    front.box(sx0, seat - 8, 9, 30, sofa, INK, sofa_hi, sofa_lo)                    # arms
    front.box(sx0 + sw0 - 9, seat - 8, 9, 30, sofa, INK, sofa_hi, sofa_lo)
    front.box(sx0 + 8, seat + 2, sw0 - 16, 16, sofa, INK, sofa_hi, sofa_lo)         # seat front
    front.rect(sx0 + 9, seat + 8, sw0 - 18, 1, sofa_lo)
    front.rect(sx0 + 12, seat + 18, 3, 4, INK)
    front.rect(sx0 + sw0 - 15, seat + 18, 3, 4, INK)
    card.kolobok("popcorm1", sx0 + 28, seat + 4)
    card.kolobok("friends", sx0 + 62, seat + 4)

    P.garland(card, x0 + 1, 180, y0 + 1, 4, seed=3, n=15)
    scx, scy = 228, 62                                                             # sconce over the sofa
    cv.rect(scx, scy + 5, 1, 4, INK)
    shade = (255, 226, 150) if dark else (236, 206, 150)
    for i in range(5):
        cv.rect(scx - 2 - i // 2, scy + i, 5 + (i // 2) * 2, 1, shade, 255 if dark else 0)
    cv.rect(scx - 4, scy + 5, 9, 1, INK)
    cv.rect(scx - 3, scy - 1, 7, 1, INK)
    if dark:
        card.light(sx + sw // 2, sy + sh // 2, 150, P.COOL, .7, sx=1.3)
        card.light(scx, scy + 4, 100, P.WARM, .8)
    return card.svg()


# ---------- the kolobok's room (playlist)

HOLD, STEP, LOOP = 3, .2, 60


def cover_hue(art):
    """Hue of the cover's most vivid frequent colour, or None for grey covers."""
    if not art:
        return None
    im = Image.open(io.BytesIO(base64.b64decode(art.split(",", 1)[1]))).convert("RGB").resize((32, 32))
    buckets = {}
    for r, g, b in im.getdata():
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s < .25 or v < .2:
            continue
        acc = buckets.setdefault(round(h * 18) % 18, [0, 0, 0, 0])
        for k, val in enumerate((1, r, g, b)):
            acc[k] += val * s * v
    if not buckets:
        return None
    wgt, r, g, b = max(buckets.values(), key=lambda a: a[0])
    return colorsys.rgb_to_hsv(r / wgt / 255, g / wgt / 255, b / wgt / 255)[0]


def hx(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 1, max(0, min(1, l)), max(0, min(1, s)))
    return "#" + "".join(f"{round(c * 255):02x}" for c in (r, g, b))


def phosphor(hue):
    """A glowing screen colour near the cover's hue: amber, green, mint, cyan or pink; deep blue and red do not glow."""
    deg = (hue if hue is not None else .08) * 360
    best = min((45, 120, 150, 180, 330), key=lambda g: min(abs(deg - g), 360 - abs(deg - g)))
    return best / 360


def mmss(sec):
    sec = round(sec)
    return f"{sec // 60}:{sec % 60:02d}"


def marquee(card, x, y, w, label, fill, window=None):
    """One line of 16px text with its top at y; when it does not fit it rests, then scrolls a character per step.
    window=(start, cycle) lets several lines take turns instead of all moving at once."""
    w = w // FS * FS
    if len(label) * FS <= w:
        return text(x, y + FS, label, fill)
    k = card.key("mq")
    card.defs.append(f'<clipPath id="{k}"><rect x="{x}" y="{y - 2}" width="{w}" height="{FS + 4}"/></clipPath>')
    line = label + "  *  "
    span = len(line) * FS
    roll = len(line) * STEP
    start, cycle = window or (HOLD, HOLD + roll)
    a, b = 100 * start / cycle, 100 * (start + roll) / cycle
    card.css.append(f".{k} {{ animation: {k} {cycle:.2f}s infinite; }} @keyframes {k} {{ 0%, {a:.2f}% {{ transform: translateX(0); "
                    f"animation-timing-function: steps({len(line)}); }} {b:.2f}%, 100% {{ transform: translateX(-{span}px); }} }}")
    run = "".join(text(x + n * span, y + FS, line, fill) for n in range(-(-w // span) + 1))
    return f'<g clip-path="url(#{k})"><g class="{k}">{run}</g></g>'


NOTE1 = ("..##", "..#.", "..#.", "..#.", "###.", "###.")
NOTE2 = ("..#####", "..#...#", "..#...#", "..#...#", "###.###", "###.###")


def note(art, x, y, fill, u=S):
    d = "".join(f"M{x + c * u} {y + r * u}h{u}v{u}h-{u}z" for r, row in enumerate(art) for c, ch in enumerate(row) if ch == "#")
    return f'<path d="{d}" fill="{fill}"/>'


def music_room(tracks, playlist, date, dark):
    """tracks: the five picked this time, the first one is playing. A kolobok in headphones has sunk into
    a beanbag; the player runs on his big monitor, the playing cover hangs on the wall."""
    now = tracks[0]
    artist = lambda tr: ", ".join(a["name"] for a in tr["artists"])
    card = Card(LW, 150, f"{playlist}: {artist(now)} - {now['title']}", dark)
    cv, x0, y0, w, floor_y = room(card, 116)
    hue = cover_hue(now.get("art"))
    wall_h = hue if hue is not None else .08
    wall = P.rgb_of(hx(wall_h, .32, .80))
    P.dots(cv, x0, y0, w, 74, wall, lit(wall, -.08), 10, "dot")
    pan = (150, 108, 74)
    cv.rect(x0, 74, w, floor_y - 74, pan)
    for xx in range(x0 + 4, x0 + w, 30):
        cv.box(xx, 80, 24, floor_y - 88, pan, None, lit(pan, .14), lit(pan, -.2))
    cv.rect(x0, 73, w, 2, INK)
    cv.rect(x0, 73, w, 1, lit(pan, .25))
    P.baseboard(cv, x0, floor_y - 3, w, WOOD_DK)
    P.planks(cv, x0, floor_y, w, cv.h - P.SLAB - floor_y, (178, 124, 80))
    card.riser()

    P.window(card, 26, 18, 36, 38, date, seed=4, curtain=P.rgb_of(hx(wall_h + .5, .34, .58)))
    P.radiator(cv, 30, 86, 7)
    # the playing cover as a poster
    if now.get("art"):
        cv.shade(79, 15, 30, 30, .84)
        cv.box(77, 12, 30, 30, (244, 240, 232), INK)
        cv.paste(pixel_image(now["art"], 26), 79, 14)
        for tx_, ty_ in ((77, 11), (104, 11)):
            cv.rect(tx_, ty_, 3, 2, (236, 226, 190))

    # desk, the monitor, the system unit
    mx, my, mw, mh = 114, 5, 159, 100
    sx, sy, sw, sh = 122, 11, 143, 84
    desk_y = 110
    plastic, plastic_hi, plastic_lo = (214, 206, 186), (238, 232, 214), (164, 156, 138)
    cv.shade_ellipse(194, 143, 82, 4, .7)
    cv.box(246, 116, 18, 26, plastic, INK, plastic_hi, plastic_lo)       # system unit under the desk
    cv.rect(249, 119, 12, 2, plastic_lo)
    cv.rect(249, 123, 12, 2, plastic_lo)
    cv.rect(249, 134, 3, 3, INK)
    card.blink(rect(259 * S, 135 * S, S, S, "#7be38c"), 1.1, 0, .35, layer=card.mid)
    P.table(cv, 110, desk_y, 164, 32, (170, 118, 74), WOOD_LO, 4)
    cv.rect(112, desk_y + 4, 160, 8, INK)
    cv.rect(113, desk_y + 4, 158, 7, (140, 94, 58))
    cv.rect(186, desk_y + 7, 10, 1, (220, 200, 150))
    cv.box(mx + mw // 2 - 26, desk_y - 3, 52, 3, plastic, INK, plastic_hi)
    cv.box(mx + mw // 2 - 12, my + mh - 1, 24, desk_y - my - mh - 1, plastic_lo, INK)
    cv.box(mx, my, mw, mh, plastic, INK, plastic_hi, plastic_lo)
    for cx_, cy_ in ((mx, my), (mx + mw - 1, my), (mx, my + mh - 1), (mx + mw - 1, my + mh - 1)):
        cv.erase(cx_, cy_, 1, 1)
    ph = phosphor(hue)
    lcd, ghost, lt, dim = hx(ph, .32, .08), hx(ph, .3, .15), hx(ph, .5, .72), hx(ph, .4, .5)
    cv.box(sx - 3, sy - 3, sw + 6, sh + 6, plastic_lo, INK, plastic_lo, plastic_hi)
    cv.rect(sx - 1, sy - 1, sw + 2, sh + 2, INK)
    cv.rect(sx, sy, sw, sh, P.rgb_of(lcd), 255)
    for xx in range(mx + 8, mx + 26, 3):
        cv.rect(xx, my + mh - 5, 2, 3, plastic_lo)
    cv.rect(mx + mw // 2 - 8, my + mh - 4, 16, 1, plastic_lo)
    cv.box(mx + mw - 22, my + mh - 6, 8, 4, plastic, INK, plastic_hi)
    card.blink(rect((mx + mw - 10) * S, (my + mh - 5) * S, S, S, "#7be38c"), 4, 0, .9, layer=card.mid)

    # the player on the screen
    card.defs.append('<filter id="glow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
                     '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    scr = []
    X, Y, inner = sx * S + 12, sy * S, sw * S - 24
    dur = now["durationMs"] / 1000
    start = round(min(67, dur * .3))
    bars = 4
    scr.append(marquee(card, X, Y + 8, inner - bars * 9 - 10, playlist, dim))
    for i in range(bars):
        bx_ = X + inner - bars * 9 + 3 + i * 9
        base = Y + 26
        k = card.key("sp")
        card.css.append(f".{k} {{ transform-origin: 0 {base}px; animation: sp .8s steps(1) {-(i * .29) % .8:.2f}s infinite; }}")
        scr.append(rect(bx_, base - 18, 6, 18, ghost) + f'<g class="{k}">{rect(bx_, base - 18, 6, 18, lt)}</g>')
    card.css.append("@keyframes sp { 0% { transform: scaleY(1); } 25% { transform: scaleY(.4); } 50% { transform: scaleY(.7); } 75% { transform: scaleY(.3); } }")
    scr.append(rect(X, Y + 32, inner, 2, ghost))
    cy0 = Y + 42
    scr.append(rect(X, cy0, 68, 68, ghost))
    if now.get("art"):
        scr.append(image(png_uri(pixel_image(now["art"], 32)), X + 2, cy0 + 2, 64, 64, True))
    tx0 = X + 80
    name_x = X + 50
    turns, clock = {}, 1.5
    for i, tr in enumerate(tracks):
        label = f"{artist(tr)} - {tr['title']}"
        name_w = (X + inner - len(mmss(tr["durationMs"] / 1000)) * FS - 16 - name_x) // FS * FS
        if len(label) * FS > name_w or (i == 0 and len(label) * FS > (X + inner - tx0) // FS * FS):
            turns[i] = clock
            clock += len(label + "  *  ") * STEP + 1.5
    cycle = clock + 1.5
    turn = lambda i: (turns[i], cycle) if i in turns else None
    scr.append(marquee(card, tx0, cy0 + 2, X + inner - tx0, f"{artist(now)} - {now['title']}", lt, turn(0)))
    ticks = "".join(f'<g class="tk" style="animation-delay:{k - LOOP}s">{text(tx0, cy0 + 62, mmss(start + k).rjust(5, "0"), lt, 32)}</g>'
                    for k in range(LOOP))
    card.css.append(f".tk {{ opacity: 0; animation: tk {LOOP}s steps(1) infinite; }} @keyframes tk {{ 0% {{ opacity: 1; }} "
                    f"{100 / LOOP - .02:.4f}% {{ opacity: 0; }} 100% {{ opacity: 0; }} }}")
    scr.append(text(tx0, cy0 + 62, "88:88", ghost, 32) + ticks)
    scr.append(text(tx0 + 176, cy0 + 62, "/ " + mmss(dur), dim))
    ky = cy0 + 76
    f0, run = max(1, round(inner * start / dur)), round(inner * LOOP / dur)
    scr.append(rect(X, ky, inner, 6, ghost))
    card.css.append(f".fill {{ transform-origin: {X}px 0; animation: fill {LOOP}s steps({LOOP}) infinite; }} "
                    f"@keyframes fill {{ to {{ transform: scaleX({(f0 + run) / f0:.4f}); }} }}")
    scr.append(f'<g class="fill">{rect(X, ky, f0, 6, lt)}</g>')
    ly0, rh = ky + 12, 24
    for i, tr in enumerate(tracks):
        ry = ly0 + i * rh
        if i == 0:
            scr.append(rect(X - 6, ry, inner + 12, rh - 2, ghost))
        col = lt if i == 0 else dim
        scr.append(text(X, ry + 19, str(i + 1), col))
        if tr.get("art"):
            scr.append(image(png_uri(pixel_image(tr["art"], 10)), X + 22, ry + 1, 20, 20, True))
        dur_s = mmss(tr["durationMs"] / 1000)
        scr.append(marquee(card, name_x, ry + 3, X + inner - len(dur_s) * FS - 16 - name_x, f"{artist(tr)} - {tr['title']}", col, turn(i)))
        scr.append(text(X + inner, ry + 19, dur_s, col, anchor="end"))
    card.over.append(f'<g filter="url(#glow)">{"".join(scr)}</g>')
    card.over.append("".join(rect(sx * S, yy, sw * S, 1, "#000", ' fill-opacity=".18"') for yy in range(sy * S + 1, (sy + sh) * S, 3)))

    # rug, beanbag, the listener and the one who cannot sit still
    bag = P.rgb_of(hx(wall_h + .5, .42, .56))
    bag_hi, bag_lo = lit(bag, .2), lit(bag, -.25)
    P.rug(cv, 64, 136, 58, 7, P.rgb_of(hx(wall_h + .08, .3, .62)), P.rgb_of(hx(wall_h + .08, .3, .72)))
    bcx, bcy = 44, 126
    cv.ellipse(bcx + 2, bcy - 12, 24, 18, INK)
    cv.ellipse(bcx + 2, bcy - 12, 23, 17, bag_lo)
    cv.ellipse(bcx, bcy - 14, 20, 14, bag)
    cv.ellipse(bcx - 8, bcy - 22, 6, 3, bag_hi)
    card.kolobok("music", bcx, bcy + 1)
    front = card.front
    front.ellipse(bcx, bcy + 5, 30, 8, INK)
    front.ellipse(bcx, bcy + 5, 29, 7, bag)
    front.ellipse(bcx - 12, bcy + 2, 9, 2, bag_hi)
    front.ellipse(bcx + 14, bcy + 3, 6, 1, bag_hi)
    front.erase(0, bcy + 12, 120, 20)
    cv.ellipse(bcx, bcy + 6, 30, 7, INK)
    cv.ellipse(bcx, bcy + 6, 29, 6, bag_lo)
    card.kolobok("dance", 92, 139)
    ncol = "#ffe2a0" if dark else hexc(bag_lo)
    for i, (art, dx, dly) in enumerate(((NOTE1, -22, 0), (NOTE2, 14, 1.3), (NOTE1, 26, 2.6))):
        card.rise(note(art, (bcx + dx) * S, (bcy - 34) * S, ncol), -12, -60, 4, dly, 16, 1)

    if P.is_new_year(date):
        P.fir(card, 16, 140, 44, cv=front)
    else:
        P.floor_lamp(card, 14, 140, 60)
    if dark:
        card.light(sx + sw // 2, sy + sh // 2, 130, tuple(int(lt[i:i + 2], 16) / 255 for i in (1, 3, 5)), .55, sx=1.3)
        card.light(56, 96, 110, P.WARM, .75)
    return card.svg()


# ---------- the entrance hall (AI models)

def hall(models, date, dark):
    """models: [{'name', 'lines'}] sorted by lines. The models are the tenants: the list hangs by the mailboxes,
    and every model's box gets as much mail as it wrote lines."""
    ground = 9
    card = Card(LW, 146 + ground, "AI Models", dark)
    cv, x0, y0, w, floor_y = room(card, 116, ground, date)
    cv.rect(x0, y0, w, 60, (232, 228, 214))
    paint = (104, 152, 150)
    cv.rect(x0, 60, w, floor_y - 60, paint)
    cv.rect(x0, 60, w, 2, lit(paint, -.3))
    rnd = random.Random(5)
    for _ in range(26):  # peeling paint, as it should be
        cv.px(rnd.randrange(x0, x0 + w), rnd.randrange(64, floor_y - 4), lit(paint, rnd.choice((-.12, .12))))
    P.baseboard(cv, x0, floor_y - 3, w, (86, 110, 112))
    P.tiles(cv, x0, floor_y, w, cv.h - ground - P.SLAB - floor_y, (196, 170, 140), (150, 104, 84), 12)
    card.riser()

    # the front door
    dx, dy, dw, dh = 12, 42, 34, 74
    door = (132, 84, 60)
    cv.box(dx - 2, dy - 2, dw + 4, dh + 2, (90, 60, 46), INK)
    cv.box(dx, dy, dw, dh, door, INK, lit(door, .2), lit(door, -.25))
    cv.rect(dx + dw // 2, dy + 1, 1, dh - 2, INK)
    for px0 in (dx + 3, dx + dw // 2 + 3):
        cv.box(px0, dy + 34, 11, 30, door, None, lit(door, -.25), lit(door, .2))
        glass = (22, 30, 62) if dark else (158, 206, 240)
        cv.box(px0, dy + 5, 11, 22, glass, INK, glow=255)
        if P.is_winter(date):
            cv.rect(px0 + 1, dy + 23, 9, 3, (188, 202, 232) if dark else P.SNOW, 255)
        if dark:
            cv.px(px0 + 3, dy + 10, (250, 244, 214), 255)
            cv.px(px0 + 7, dy + 15, (240, 196, 104), 255)
    cv.rect(dx + dw // 2 - 3, dy + 38, 2, 4, (230, 200, 110))
    cv.rect(dx + dw // 2 + 2, dy + 38, 2, 4, (230, 200, 110))
    cv.box(dx + 8, dy - 12, 18, 8, (70, 150, 110), INK, glow=200)                   # exit sign
    card.over.append(text((dx + 17) * S, (dy - 6) * S + 1, "EXIT", "#e8fff0", 8, "middle"))
    cv.rect(dx - 4, floor_y + 4, dw + 8, 6, INK)
    cv.rect(dx - 3, floor_y + 5, dw + 6, 4, (120, 90, 70))
    for xx in range(dx - 2, dx + dw + 3, 3):
        cv.rect(xx, floor_y + 5, 1, 4, (150, 116, 90))

    # list of tenants
    bx, by, bw, bh = 56, 7, 152, 100
    cv.shade(bx + 2, by + 3, bw, bh, .82)
    cv.box(bx, by, bw, bh, (150, 104, 60), INK, (190, 140, 88), (110, 74, 44))
    felt = (40, 46, 62)
    cv.rect(bx + 3, by + 3, bw - 6, bh - 6, INK)
    cv.rect(bx + 4, by + 4, bw - 8, bh - 8, felt, 170)
    for yy in range(by + 6, by + bh - 5, 3):
        cv.rect(bx + 4, yy, bw - 8, 1, lit(felt, .05), 170)
    total = sum(m["lines"] for m in models) or 1
    shown = 6
    rest = models[shown:]
    labs = {}
    for m in models:
        lab = MODEL_LAB.get(m["name"], m["name"])
        labs[lab] = labs.get(lab, 0) + m["lines"]
    stats_block(card, (bx + 8) * S, (by + 4) * S, (bw - 16) * S, "AI MODELS · ALL TIME", short(total),
                "lines written", "with AI", [(m["name"], short(m["lines"]), m["lines"] / total) for m in models[:shown]],
                f"+ {len(rest)} more · {short(sum(m['lines'] for m in rest))}" if rest else "", "#f2f4fa", "#98a6c8", "#ffd98a")

    # mailboxes: one per model, the more lines the more mail
    mx, my = 216, 18
    boxc = (96, 124, 160)
    cv.shade(mx + 2, my + 2, 53, 4 * 13 + 2, .82)
    cv.box(mx - 1, my - 1, 54, 4 * 13 + 2, (60, 78, 104), INK)
    top_lines = models[0]["lines"] if models else 1
    for i, m in enumerate(models[:8]):
        r, c = divmod(i, 2)
        px0, py0 = mx + 1 + c * 26, my + 1 + r * 13
        cv.box(px0, py0, 25, 12, boxc, INK, lit(boxc, .25), lit(boxc, -.25))
        cv.rect(px0 + 11, py0 + 3, 11, 1, INK)
        n = max(1, round(4 * (m["lines"] / top_lines) ** .5))
        for k in range(n):  # letters sticking out of the slot
            cv.rect(px0 + 12 + k * 2, py0 + 1 + (k % 2), 2, 2, (250, 246, 236))
        cv.rect(px0 + 16, py0 + 7, 3, 2, (40, 52, 72))
        card.over.append(tile_logo(m["name"], px0 * S + 6, py0 * S + 6, 24))
    if labs:
        top_lab, top = max(labs.items(), key=lambda kv: kv[1])
        nx, ny = 216, 76                                                              # a notice pinned under the boxes
        cv.shade(nx + 1, ny + 1, 52, 26, .85)
        cv.rect(nx, ny, 52, 26, (246, 240, 222), 200)
        cv.rect(nx, ny + 25, 52, 1, (206, 198, 176), 200)
        cv.rect(nx + 24, ny - 1, 3, 3, (214, 70, 60))
        ink = "#4a3a34"
        card.over.append(text((nx + 26) * S, ny * S + 26, "TOP LAB", "#9a8a7a", anchor="middle"))
        card.over.append(text((nx + 26) * S, ny * S + 48, top_lab[:9], ink, anchor="middle"))
        card.over.append(text((nx + 26) * S, ny * S + 70, pct(top / total), ink, anchor="middle"))

    card.mid.append(text(182 * S, 113 * S, "ПРЕВЕД", hexc(lit(paint, -.3) if not dark else (44, 64, 70)), 8))
    P.radiator(cv, 224, 122 - 14 - 4, 8)
    card.kolobok("read", 252, 136)
    cv.shade_ellipse(252, 136, 12, 2, .75)
    card.kolobok("hi", 36, 138)
    cv.shade_ellipse(34, 138, 13, 2, .75)
    P.ceiling_lamp(card, 30, 8, (200, 206, 196), power=.85, radius=110)
    P.ceiling_lamp(card, 242, 6, (200, 206, 196), power=.8, radius=100)
    if dark:
        card.light(132, 50, 130, P.WARM, .3, sx=1.5)
    return card.svg()
