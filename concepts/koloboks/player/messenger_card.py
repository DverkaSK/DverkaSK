"""AI Models card as a 2006 pixel messenger window, a sibling of the player card (same skin, font and koloboks).

Contact list: one group per lab, its models as contacts with a pixel logo avatar, lines and a share bar.
Info pane: an LCD with the all-time total rolling in like an odometer, then every lab's share as a
segment bar with a legend. gamer1 types on the roof over the list, umnik2 watches over the info pane.
Everything shown is real data from WakaTime's ai_model_breakdown.
"""
import base64
import random
import time

from player_card import (ASSETS, C, FS, U, W, backlight, bevel, font_face, glare, kolobok_colors, rect,
                         recolor_kolobok, scanlines, skin, sprite, stepped, text)

MODEL_LAB = {'Claude': 'Anthropic', 'Opus': 'Anthropic', 'Sonnet': 'Anthropic', 'Haiku': 'Anthropic', 'GPT': 'OpenAI',
             'Gemini': 'Google', 'DeepSeek': 'DeepSeek', 'Grok': 'xAI', 'Qwen': 'Alibaba'}
LOGO = {'Claude': 'claude', 'Opus': 'claude', 'Sonnet': 'claude', 'Haiku': 'claude', 'GPT': 'openai',
        'Gemini': 'gemini', 'DeepSeek': 'deepseek', 'Grok': 'grok', 'Qwen': 'qwen', 'OpenCode': 'opencode',
        'Opencode-Cli': 'opencode'}
MAX_CONTACTS = 6  # expanded rows; groups that do not fit stay collapsed with their model count and lines

EXPANDED = ("#######",
            ".#####.",
            "..###..",
            "...#...")
COLLAPSED = ("#...",
             "##..",
             "###.",
             "####",
             "###.",
             "##..",
             "#...")


def pixels(art, x, y, fill):
    d = "".join(f"M{x + c * U} {y + r * U}h{U}v{U}h-{U}z" for r, row in enumerate(art) for c, ch in enumerate(row) if ch == "#")
    return f'<path d="{d}" fill="{fill}"/>'


def grouped(num):
    return f"{num:,}".replace(",", " ")


def pct(share):
    return "<1%" if share < .01 else f"{share * 100:.0f}%"


def avatar(name, x, y):
    """32px light tile (logos are drawn for white backgrounds) with the 14px pixel logo, or the initial."""
    out = bevel(x, y, 32, 32, "#ecebe6")
    logo = ASSETS / "avatars" / f"{LOGO.get(name, '')}.png"
    if LOGO.get(name) and logo.exists():
        b64 = base64.b64encode(logo.read_bytes()).decode()
        return out + (f'<image x="{x + 2}" y="{y + 2}" width="28" height="28" style="image-rendering:pixelated" '
                      f'href="data:image/png;base64,{b64}"/>')
    return out + text(x + 16, y + 24, name[:1].upper(), "#3a3a3a", "middle")


def odometer(x, base, value, fill, css, defs, size=32, dur=1.6):
    """`value` as digits that roll up from 0 once, each column in whole-digit steps (crisp pixels)."""
    s = grouped(value)
    out = ""
    for i, ch in enumerate(s):
        cx = x + i * size
        if not ch.isdigit() or ch == "0":
            out += text(cx, base, ch, fill, size=size)
            continue
        d = int(ch)
        key = f"od{i}"
        defs.append(f'<clipPath id="c-{key}"><rect x="{cx}" y="{base - size - 2}" width="{size}" height="{size + 4}"/></clipPath>')
        col = "".join(text(cx, base + k * (size + 8), str(k), fill, size=size) for k in range(d + 1))
        css.append(f".{key} {{ transform: translateY(-{d * (size + 8)}px); animation: {key} {dur + i * .12:.2f}s steps({d}) both; }}"
                   f" @keyframes {key} {{ from {{ transform: translateY(0); }} }}")
        out += f'<g clip-path="url(#c-{key})"><g class="{key}">{col}</g></g>'
    return out


def card_svg(models, dark=True, seed=None):
    """models: [{'name', 'lines'}] sorted by lines. `seed` picks the skin hue and kolobok colours
    (default: today's date, so one day's renders agree and the colours change daily)."""
    seed = seed if seed is not None else time.strftime("%Y-%m-%d")
    total = sum(m["lines"] for m in models) or 1
    C.clear()
    C.update(skin(random.Random(f"skin|{seed}").random()))

    groups = {}
    for m in models:
        groups.setdefault(MODEL_LAB.get(m["name"], "Other"), []).append(m)
    labs = sorted(groups.items(), key=lambda kv: (kv[0] == "Other", -sum(m["lines"] for m in kv[1])))
    lab_col = [C["title_b"], C["lcd_txt"], C["eq"][len(C["eq"]) // 2], C["btn_ico"], C["hi"]]

    parts, css, defs = [], [], []
    roof, P = 56, 8
    title_h, grp_h, row_h = 32, 28, 40
    budget, rows = MAX_CONTACTS, []
    for lab, ms in labs:
        open_ = len(ms) <= budget
        rows.append(("group", lab, ms, open_))
        if open_:
            budget -= len(ms)
            rows += [("contact", lab, m, None) for m in ms]
    list_h = 12 + sum(grp_h if r[0] == "group" else row_h for r in rows)
    pane_h = max(list_h, 296)
    body_h = P + title_h + 8 + pane_h + P
    y0 = roof

    # chassis, same as the player
    parts.append(stepped(0, y0, W, body_h, 3, C["ink"]))
    parts.append(stepped(U, y0 + U, W - 2 * U, body_h - 2 * U, 2, C["lo"]))
    parts.append(stepped(U, y0 + U, W - 3 * U, body_h - 3 * U, 2, C["hi"]))
    parts.append(stepped(2 * U, y0 + 2 * U, W - 4 * U, body_h - 4 * U, 1, C["chassis"]))
    for yy in range(y0 + 8, y0 + body_h - 6, 4):
        parts.append(rect(6, yy, W - 12, U, C["chassis2"]))

    # title bar
    tx, ty, tw = P, y0 + P, W - 2 * P
    parts.append(rect(tx, ty, tw, title_h, C["ink"]))
    for i, col in enumerate([C["title_a"]] * 3 + [C["title_b"]] * 8 + [C["title_c"]] * 4):
        parts.append(rect(tx + U, ty + U + i * U, tw - 2 * U, U, col))
    cap, sub = "AI Models", "· all time · WakaTime"
    parts.append(text(tx + 12, ty + 23, cap, C["title_txt"]))
    sub_x = tx + 12 + (len(cap) + 1) * FS
    parts.append(text(sub_x, ty + 23, sub, C["title_dim"]))
    gx0, gx1 = sub_x + (len(sub) + 1) * FS, tx + tw - 3 * 26 - 14
    for yy in (ty + 10, ty + 15, ty + 20):
        parts.append(rect(gx0, yy, gx1 - gx0, U, C["title_c"]) + rect(gx0, yy + U, gx1 - gx0, U, C["title_a"]))
    glyphs = ("M5 13h10v2h-10z",
              "M5 5h10v2h-10z M5 7h2v6h-2z M13 7h2v6h-2z M5 13h10v2h-10z",
              "M5 5h2v2h-2z M13 5h2v2h-2z M7 7h2v2h-2z M11 7h2v2h-2z M9 9h2v2h-2z"
              " M7 11h2v2h-2z M11 11h2v2h-2z M5 13h2v2h-2z M13 13h2v2h-2z")
    for i, d in enumerate(glyphs):
        bx = tx + tw - 26 * (3 - i) - 6
        parts.append(bevel(bx, ty + 5, 22, 22, C["face"]))
        parts.append(f'<path transform="translate({bx + 1} {ty + 6})" d="{d}" fill="{C["btn_ico"]}"/>')

    # contact list
    ly = ty + title_h + 8
    lw = 470
    parts.append(bevel(P, ly, lw, pane_h, C["list_bg"], up=False))
    yy = ly + 6
    top = models[0]["name"] if models else None
    for kind, lab, data, open_ in rows:
        if kind == "group":
            parts.append(rect(P + 6, yy, lw - 12, grp_h, C["list_alt"]))
            parts.append(pixels(EXPANDED, P + 14, yy + 10, C["title_b"]) if open_ else
                         pixels(COLLAPSED, P + 16, yy + 7, C["title_b"]))
            parts.append(text(P + 36, yy + 21, f"{lab} ({len(data)})", C["title_b"]))
            if not open_:
                parts.append(text(P + lw - 14, yy + 21, grouped(sum(m["lines"] for m in data)), C["list_txt"], "end"))
            yy += grp_h
            continue
        m = data
        cur = m["name"] == top
        if cur:  # the top model is the selected contact, like the playing track in the player
            parts.append(rect(P + 6, yy, lw - 12, row_h, C["cur_bg"]))
        col = C["cur_txt"] if cur else C["list_txt"]
        parts.append(avatar(m["name"], P + 30, yy + 4))
        parts.append(text(P + 74, yy + 25, m["name"], col))
        parts.append(text(P + lw - 14, yy + 25, grouped(m["lines"]), col, "end"))
        # share of all AI lines: a thin bar under the name that fills in once
        bar_x, bar_w = P + 74, lw - 14 - 74 - 8 * FS - 12
        share = m["lines"] / total
        fill = max(U, round(bar_w * share / U) * U)
        parts.append(rect(bar_x, yy + 31, bar_w, U, C["list_alt"] if not cur else C["title_c"]))
        key = f"sb{len(css)}"
        css.append(f".{key} {{ transform-origin: {bar_x}px 0; animation: grow 1.2s steps(12) {.3 + len(css) * .08:.2f}s both; }}")
        parts.append(f'<g class="{key}">{rect(bar_x, yy + 31, fill, U, C["cur_txt"] if cur else C["title_b"])}</g>')
        yy += row_h
    css.append("@keyframes grow { from { transform: scaleX(0); } }")
    parts.append(backlight(P, ly, lw, pane_h, .06))

    # info pane: LCD with the total, then lab shares
    ix = P + lw + 8
    iw = W - P - ix
    lcd_h = 120
    parts.append(bevel(ix, ly, iw, lcd_h, C["lcd"], up=False))
    defs.append('<filter id="glow" x="-10%" y="-30%" width="120%" height="160%">'
                '<feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/>'
                '<feMergeNode in="SourceGraphic"/></feMerge></filter>')
    s = grouped(total)
    big = 32 if len(s) * 32 <= iw - 28 else 24
    parts.append(f'<g filter="url(#glow)">{text(ix + 14, ly + 30, "LINES BY AI", C["lcd_dim"])}'
                 f'{text(ix + 14, ly + 74, "".join("8" if c.isdigit() else c for c in s), C["lcd_ghost"], size=big)}'
                 f'{odometer(ix + 14, ly + 74, total, C["lcd_txt"], css, defs, big)}'
                 f'{text(ix + 14, ly + 104, f"{len(models)} models · {len(groups)} labs", C["lcd_dim"])}</g>')
    parts.append(backlight(ix, ly, iw, lcd_h) + scanlines(ix, ly, iw, lcd_h) + glare(ix, ly, iw, lcd_h))

    # lab shares: 20 segments of 5% each, lit in each lab's colour, filling in one by one
    sy = ly + lcd_h + 8
    sh = pane_h - lcd_h - 8
    parts.append(bevel(ix, sy, iw, sh, C["list_bg"], up=False))
    segs, gap = 20, U
    seg_w = (iw - 28 - (segs - 1) * gap) // segs
    bx0 = ix + 14 + (iw - 28 - segs * seg_w - (segs - 1) * gap) // 2
    shares = [(lab, sum(m["lines"] for m in ms) / total) for lab, ms in labs]
    # largest-remainder rounding so the segments add up to exactly 20 and a used lab keeps at least one
    raw = [sh_ * segs for _, sh_ in shares]
    cnt = [int(r) for r in raw]
    for k in sorted(range(len(raw)), key=lambda k: raw[k] - cnt[k], reverse=True)[: segs - sum(cnt)]:
        cnt[k] += 1
    seg_cols = [lab_col[min(k, len(lab_col) - 1)] for k, n in enumerate(cnt) for _ in range(n)]
    parts.append(text(ix + 14, sy + 28, "SHARE", C["lcd_dim"]))
    for k, col in enumerate(seg_cols):
        x = bx0 + k * (seg_w + gap)
        parts.append(rect(x, sy + 40, seg_w, 20, C["list_alt"]))
        css.append(f".sg{k} {{ animation: lit .01s {.4 + k * .06:.2f}s both; }}")
        parts.append(f'<g class="sg{k}">{rect(x, sy + 40, seg_w, 20, col)}</g>')
    css.append("@keyframes lit { from { opacity: 0; } }")
    for k, (lab, share) in enumerate(shares):
        ry = sy + 92 + k * 26
        if ry > sy + sh - 8:
            break
        col = lab_col[min(k, len(lab_col) - 1)]
        parts.append(rect(ix + 14, ry - 12, 12, 12, col))
        parts.append(text(ix + 36, ry, lab, C["list_txt"]))
        parts.append(text(ix + iw - 14, ry, pct(share), C["list_txt"], "end"))
    parts.append(backlight(ix, sy, iw, sh, .06))

    # koloboks: the coder types on the roof over the list, the clever one sits over the info pane
    h_gamer, h_umnik = kolobok_colors([{"id": f"kolobok|{seed}"}], C["hue_a"], C["hue_p"])
    parts.append(sprite("gamer1", P + 150, y0 + 2, recolor_kolobok(ASSETS / "koloboks" / "gamer1.png", h_gamer)))
    parts.append(sprite("umnik2", ix + iw // 2, y0 + 2, recolor_kolobok(ASSETS / "koloboks" / "umnik2.png", h_umnik)))

    H = y0 + body_h
    style = ("<style>" + font_face() + " " + " ".join(css) +
             " @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }</style>")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'shape-rendering="crispEdges"><title>AI Models</title>{style}<defs>{"".join(defs)}</defs>{"".join(parts)}</svg>\n')
