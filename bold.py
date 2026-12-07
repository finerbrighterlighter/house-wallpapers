"""Bold styles (owner picked from spike sheets 3 and 4, 2026-12-07).

split       A1  two colour fields; a giant wordmark changes colour at the field edge
letterpress B2  ink pressed into paper, a blind duck beside it
emboss      B1  the duck raised from a card of the ground colour
city        D2  the duck as blocks rising from an isometric block terrain
blueprint   E1  drawing sheet of the duck: elevation, dimensions, isometric view, title block
fjord       C1  Trondheim fjord: night on navy and dark, a December day on white

Each style takes (g, w, h, cfg) like the styles in make.py. A portrait canvas (h > w) gets a phone layout:
nothing important in the top 35 % (clock), the mark above the bottom 10 % (dock).
Shaded faces, paper colour and textures are wallpaper-only exceptions to the flat palette (design doc).
"""
import math
import random
import re

from marks import (NAVY, WHITE, YELLOW, LOCKUP, WORDMARK, DUCK, hs_root, asset, place, ratio, ground_rect,
                   lockup_low_left, text)

DARK = "#0B0E14"


def kind(g) -> str:
    return {NAVY: "navy", WHITE: "white"}.get(g.bg, "dark")


def unit(w, h) -> float:
    """Scale for fixed-size details: 1.0 on a 2160 px short side."""
    return min(w, h) / 2160


def grain(w, h, alpha, fid="grain") -> str:
    return (f'<defs><filter id="{fid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
            f'baseFrequency="0.9" numOctaves="2" seed="4"/><feColorMatrix type="matrix" '
            f'values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 {alpha} 0"/></filter></defs>'
            f'<rect width="{w}" height="{h}" filter="url(#{fid})"/>')


# ---------------------------------------------------------------- split (A1)

def split(g, w, h, cfg):
    """Ground field + yellow field. The wordmark is the ground's mark colour on the ground field and navy
    on the yellow field (both allowed pairs). One caption: the field line."""
    k = unit(w, h)
    _, vw, vh, _ = asset(WORDMARK)
    out = [ground_rect(g, w, h)]
    if h > w:   # phone: yellow field below, letters straddle the edge
        edge = 0.70 * h
        wm_h = 0.20 * h
        y = edge - 0.58 * wm_h
        yfield = f'<rect y="{edge:.0f}" width="{w}" height="{h - edge:.0f}" fill="{YELLOW}"/>'
        clip_a = f'<rect width="{w}" height="{edge:.0f}"/>'
        clip_b = f'<rect y="{edge:.0f}" width="{w}" height="{h - edge:.0f}"/>'
        x = -0.03 * w
        cap_x, cap_y, fs = 0.08 * w, 0.40 * h, 0.032 * w
    else:
        edge = 0.64 * w
        wm_h = 0.62 * h
        y = 0.97 * h - wm_h
        yfield = f'<rect x="{edge:.0f}" width="{w - edge:.0f}" height="{h}" fill="{YELLOW}"/>'
        clip_a = f'<rect width="{edge:.0f}" height="{h}"/>'
        clip_b = f'<rect x="{edge:.0f}" width="{w - edge:.0f}" height="{h}"/>'
        x = -0.02 * w
        cap_x, cap_y, fs = 0.06 * h * 2, 0.09 * h, 56 * k
    if cfg.get("_bare"):
        return "".join(out) + yfield
    ww = wm_h * vw / vh
    a, _ = place(WORDMARK, x, y, ww, g.mark)
    b, _ = place(WORDMARK, x, y, ww, NAVY)
    out += [yfield, f'<defs><clipPath id="fa">{clip_a}</clipPath><clipPath id="fb">{clip_b}</clipPath></defs>',
            f'<g clip-path="url(#fa)">{a}</g><g clip-path="url(#fb)">{b}</g>',
            f'<rect x="{cap_x:.0f}" y="{cap_y:.0f}" width="{fs * 9:.0f}" height="{max(3, fs * 0.1):.0f}" fill="{g.mark}"/>',
            text(cap_x, cap_y + fs * 1.9, cfg["field"].upper(), fs, g.mark, 700, spacing=0.06)]
    return "".join(out)


# ---------------------------------------------------------------- letterpress (B2) and emboss (B1)

PAPER = {"navy": NAVY, "white": "#FBFAF7", "dark": DARK}


def inner_shadow(fid, dx, dy, blur, colour, opacity, keep_source=True):
    merge = ('<feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="ish"/></feMerge>' if keep_source
             else '<feMerge><feMergeNode in="ish"/></feMerge>')
    return (f'<filter id="{fid}" x="-5%" y="-5%" width="110%" height="110%">'
            f'<feOffset in="SourceAlpha" dx="{dx:.1f}" dy="{dy:.1f}"/><feGaussianBlur stdDeviation="{blur:.1f}" result="o"/>'
            f'<feComposite operator="out" in="SourceAlpha" in2="o" result="inv"/>'
            f'<feFlood flood-color="{colour}" flood-opacity="{opacity}"/><feComposite operator="in" in2="inv" result="ish"/>'
            f'{merge}</filter>')


def letterpress(g, w, h, cfg):
    k = unit(w, h)
    kd = kind(g)
    paper = PAPER[kd]
    light = kd == "white"
    blind_col, blind_op = ("#4A5570", 0.35) if light else ("#000000", 0.65)
    defs = ('<defs>' + inner_shadow("deb", 5 * k, 6 * k, 4 * k, "#000000", 0.55 if light else 0.7)
            + inner_shadow("blind", 6 * k, 7 * k, 5 * k, blind_col, blind_op, keep_source=False) + '</defs>')
    _, vw, vh, _ = asset(WORDMARK)
    if h > w:
        ww = 0.80 * w
        wx, wy = 0.10 * w, 0.66 * h
        dw, dx, dy = 0.46 * w, 0.27 * w, 0.40 * h
        fs = 0.03 * w
    else:
        ww = 0.44 * w
        wx, wy = 0.10 * w, 0.5 * h - ww * vh / vw / 2
        dw, dx, dy = 0.26 * w, 0.64 * w, 0.30 * h
        fs = 44 * k
    if cfg.get("_bare"):
        return f'<rect width="{w}" height="{h}" fill="{paper}"/>' + grain(w, h, 0.07 if light else 0.12)
    wm, _ = place(WORDMARK, wx, wy, ww, g.mark, mark=True)
    duck, _ = place(DUCK, dx, dy, dw, paper, paper)
    cap = text(wx, wy + ww * vh / vw + fs * 2.6, cfg["field"], fs, "#5A6785" if light else g.line)
    return (f'<rect width="{w}" height="{h}" fill="{paper}"/>' + grain(w, h, 0.07 if light else 0.12) + defs
            + f'<g filter="url(#deb)">{wm}</g><g filter="url(#blind)">{duck}</g>' + cap)


EMBOSS = {"navy": ("#3A5C9E", "#000A1F"), "white": ("#FFFFFF", "#AEB9CF"), "dark": ("#262D3B", "#000000")}


def emboss(g, w, h, cfg):
    k = unit(w, h)
    hi, sh = EMBOSS[kind(g)]
    f = (f'<defs><filter id="emb" x="-10%" y="-10%" width="120%" height="120%">'
         f'<feGaussianBlur in="SourceAlpha" stdDeviation="{7 * k:.1f}" result="b"/>'
         f'<feOffset in="b" dx="{-9 * k:.1f}" dy="{-9 * k:.1f}" result="hi"/><feFlood flood-color="{hi}"/>'
         f'<feComposite in2="hi" operator="in" result="hic"/>'
         f'<feOffset in="b" dx="{11 * k:.1f}" dy="{11 * k:.1f}" result="sh"/><feFlood flood-color="{sh}" flood-opacity=".9"/>'
         f'<feComposite in2="sh" operator="in" result="shc"/>'
         f'<feMerge><feMergeNode in="shc"/><feMergeNode in="hic"/><feMergeNode in="SourceGraphic"/></feMerge>'
         f'</filter></defs>')
    if cfg.get("_bare"):
        return ground_rect(g, w, h) + grain(w, h, 0.05 if kind(g) == "white" else 0.10)
    if h > w:
        duck, _ = place(DUCK, 0.14 * w, 0.40 * h, 0.72 * w, g.bg, g.bg)
    else:
        duck, _ = place(DUCK, 0.36 * w, 0.24 * h, 0.34 * w, g.bg, g.bg)
    return (ground_rect(g, w, h) + grain(w, h, 0.05 if kind(g) == "white" else 0.10) + f
            + f'<g filter="url(#emb)">{duck}</g>' + lockup_low_left(g, w, h)[0])


# ---------------------------------------------------------------- isometric blocks

C30, S30 = math.cos(math.pi / 6), math.sin(math.pi / 6)


def duck_cells() -> list[tuple[int, int, bool]]:
    """(column, row counted up, is beak) for each square of the logo duck (114-unit pitch)."""
    s = (hs_root() / "assets" / DUCK).read_text()
    return [(int(x) // 114, 3 - int(y) // 114, fill == YELLOW)
            for x, y, fill in re.findall(r'<rect x="(\d+)" y="(\d+)"[^>]*fill="(#[0-9A-F]+)"', s)]


def iso(ox, oy, s):
    return lambda x, y, z: (ox + (x - z) * C30 * s, oy + (x + z) * S30 * s - y * s)


def poly(pts, fill, extra=""):
    return '<polygon points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" fill="{fill}"{extra}/>'


def cube(P, x, y, z, faces, k=1.0, extra=""):
    """faces = (top, left, right) fills."""
    top = [P(x, y + k, z), P(x + k, y + k, z), P(x + k, y + k, z + k), P(x, y + k, z + k)]
    left = [P(x, y, z + k), P(x + k, y, z + k), P(x + k, y + k, z + k), P(x, y + k, z + k)]
    right = [P(x + k, y, z), P(x + k, y, z + k), P(x + k, y + k, z + k), P(x + k, y + k, z)]
    return poly(top, faces[0], extra) + poly(left, faces[1], extra) + poly(right, faces[2], extra)


YEL_FACES = ("#FFE866", "#FFDC00", "#D8B800")
CITY = {  # ground: (terrain faces, duck faces)
    "navy": (("#16397A", "#001A4A", "#0A2A66"), ("#FFFFFF", "#C9D1E0", "#E3E8F0")),
    "dark": (("#1A202C", "#0F131B", "#151A24"), ("#FFFFFF", "#C9D1E0", "#E3E8F0")),
    "white": (("#EEF1F6", "#D3DAE6", "#E1E6EE"), ("#2D5BB0", "#0B2A6B", "#0B3378")),
}


def city(g, w, h, cfg):
    """Low block terrain over the whole canvas; the duck rises from a clear patch, beak lit."""
    terrain, duckf = CITY[kind(g)]
    s = (0.045 * h) if w > h else (0.07 * w)
    tx, ty = (0.5 * w, 0.55 * h) if w > h else (0.5 * w, 0.62 * h)
    dxo, dzo = 4, 2                      # duck offset on the grid
    ox = tx - (2 + dxo - dzo) * C30 * s
    oy = ty - (2 + dxo + dzo) * S30 * s + 1.5 * s
    P = iso(ox, oy, s)
    n = int(max(w, h) / s) + 4
    blocks = []
    for gx in range(-n, n):
        for gz in range(-n, n):
            sx, sy = P(gx + 0.5, 0, gz + 0.5)
            if not (-2 * s < sx < w + 2 * s and -3 * s < sy < h + 2 * s):
                continue
            near = abs(gx - (dxo + 2)) < 5 and abs(gz - dzo) < 4
            rnd = random.Random(gx * 7919 + gz * 104729)
            hgt = 0 if near or rnd.random() >= 0.18 else rnd.choice([1, 1, 2])
            for y in range(-1, hgt):
                blocks.append((gx, y, gz, terrain))
    for c, r, beak in ([] if cfg.get("_bare") else duck_cells()):
        blocks.append((c + dxo, r, dzo, YEL_FACES if beak else duckf))
    blocks.sort(key=lambda b: (b[0] + b[2], b[1]))
    return ground_rect(g, w, h) + "".join(cube(P, x, y, z, f) for x, y, z, f in blocks)


# ---------------------------------------------------------------- blueprint (E1)

SHEET = {  # ground: (grid, ink, line)
    "navy": ("#0E2C66", WHITE, "#7F9BD0"),
    "white": ("#EEF1F6", NAVY, "#8E9AB3"),
    "dark": ("#141925", WHITE, "#5A6785"),
}


def dim_h(x1, x2, y, label, col, k):
    a, t = 18 * k, 30 * k
    return (f'<g stroke="{col}" stroke-width="{2.5 * k:.1f}" fill="none"><line x1="{x1:.0f}" y1="{y:.0f}" x2="{x2:.0f}" y2="{y:.0f}"/>'
            f'<line x1="{x1:.0f}" y1="{y - t:.0f}" x2="{x1:.0f}" y2="{y + t:.0f}"/><line x1="{x2:.0f}" y1="{y - t:.0f}" x2="{x2:.0f}" y2="{y + t:.0f}"/>'
            f'<polyline points="{x1 + a:.0f},{y - 8 * k:.0f} {x1:.0f},{y:.0f} {x1 + a:.0f},{y + 8 * k:.0f}"/>'
            f'<polyline points="{x2 - a:.0f},{y - 8 * k:.0f} {x2:.0f},{y:.0f} {x2 - a:.0f},{y + 8 * k:.0f}"/></g>'
            + text((x1 + x2) / 2, y - 16 * k, label, 34 * k, col, anchor="middle"))


def dim_v(x, y1, y2, label, col, k):
    a, t = 18 * k, 30 * k
    cx, cy = x - 22 * k, (y1 + y2) / 2
    return (f'<g stroke="{col}" stroke-width="{2.5 * k:.1f}" fill="none"><line x1="{x:.0f}" y1="{y1:.0f}" x2="{x:.0f}" y2="{y2:.0f}"/>'
            f'<line x1="{x - t:.0f}" y1="{y1:.0f}" x2="{x + t:.0f}" y2="{y1:.0f}"/><line x1="{x - t:.0f}" y1="{y2:.0f}" x2="{x + t:.0f}" y2="{y2:.0f}"/>'
            f'<polyline points="{x - 8 * k:.0f},{y1 + a:.0f} {x:.0f},{y1:.0f} {x + 8 * k:.0f},{y1 + a:.0f}"/>'
            f'<polyline points="{x - 8 * k:.0f},{y2 - a:.0f} {x:.0f},{y2:.0f} {x + 8 * k:.0f},{y2 - a:.0f}"/></g>'
            f'<g transform="rotate(-90 {cx:.0f} {cy:.0f})">{text(cx, cy, label, 34 * k, col, anchor="middle")}</g>')


def title_block(x, y, rows, ink, line, k):
    w, rh = 1100 * k, 62 * k
    out = [f'<g stroke="{line}" stroke-width="{3 * k:.1f}" fill="none"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{rh * len(rows):.0f}"/>']
    for i in range(1, len(rows)):
        out.append(f'<line x1="{x:.0f}" y1="{y + i * rh:.0f}" x2="{x + w:.0f}" y2="{y + i * rh:.0f}"/>')
    out.append(f'<line x1="{x + 260 * k:.0f}" y1="{y:.0f}" x2="{x + 260 * k:.0f}" y2="{y + rh * len(rows):.0f}"/></g>')
    for i, (key, val) in enumerate(rows):
        out.append(text(x + 20 * k, y + i * rh + 42 * k, key, 26 * k, line, 700, spacing=0.12))
        out.append(text(x + 285 * k, y + i * rh + 43 * k, val, 32 * k, ink))
    return "".join(out)


def blueprint(g, w, h, cfg):
    grid, ink, line = SHEET[kind(g)]
    k = unit(w, h)
    m = 60 * k
    step = 48 * k
    out = [ground_rect(g, w, h), f'<g stroke="{grid}" stroke-width="{1.5 * k:.1f}">']
    x = 0.0
    while x < w:
        out.append(f'<line x1="{x:.0f}" y1="0" x2="{x:.0f}" y2="{h}"/>')
        x += step
    y = 0.0
    while y < h:
        out.append(f'<line x1="0" y1="{y:.0f}" x2="{w}" y2="{y:.0f}"/>')
        y += step
    out.append(f'</g><rect x="{m:.0f}" y="{m:.0f}" width="{w - 2 * m:.0f}" height="{h - 2 * m:.0f}" fill="none" '
               f'stroke="{line}" stroke-width="{4 * k:.1f}"/>')
    if cfg.get("_bare"):
        return "".join(out)
    portrait = h > w
    s = 0.62 * w / 556 if portrait else 2.4 * k     # px per duck unit
    ox, oy = ((w - 556 * s) / 2, 0.40 * h) if portrait else (0.11 * w, 0.22 * h)
    for c, r, beak in duck_cells():
        cx, cy = ox + c * 114 * s, oy + (3 - r) * 114 * s
        fill = f'fill="{YELLOW}"' if beak else 'fill="none"'
        out.append(f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{100 * s:.0f}" height="{100 * s:.0f}" {fill} '
                   f'stroke="{ink}" stroke-width="{4 * k:.1f}"/>')
    out.append(dim_h(ox, ox + 556 * s, oy - 110 * k, "556", line, k))
    out.append(dim_h(ox + 228 * s, ox + 328 * s, oy + 442 * s + 110 * k, "100", line, k))
    out.append(dim_h(ox + 328 * s, ox + 342 * s, oy + 442 * s + 200 * k, "14", line, k))
    out.append(dim_v(ox - 110 * k, oy, oy + 442 * s, "442", line, k))
    out.append(text(ox, oy + 442 * s + 330 * k, "FRONT ELEVATION", 34 * k, ink, 700, spacing=0.1))
    if not portrait:
        sz = 110 * k
        P = iso(0.70 * w, 0.42 * h, sz)
        cells = sorted(duck_cells(), key=lambda t: (t[0], t[1]))
        for c, r, beak in cells:
            out.append(cube(P, c, r, 0, (YELLOW if beak else g.bg,) * 3, 0.88,
                            f' stroke="{ink}" stroke-width="{3 * k:.1f}"'))
        out.append(text(0.62 * w, 0.58 * h, "ISOMETRIC · 1 MODULE DEEP", 34 * k, ink, 700, spacing=0.1))
    tb_w = 1100 * k
    out.append(title_block(w - m - 40 * k - tb_w, h - m - 40 * k - 4 * 62 * k,
                           [("TITLE", "Logo duck"), ("OWNER", "Htun Teza"),
                            ("MODULE", "100 + 14 gap, 4 × 5 grid"), ("SHEET", "1 / 1")], ink, line, k))
    return "".join(out)


# ---------------------------------------------------------------- fjord (C1)

FJORD = {  # ground: sky top, sky bottom, ridges far -> near, water, lights, stars, sun
    "navy": ("#00122F", "#001D52", ("#0A2C6B", "#062253", "#031634"), "#00163F", YELLOW, True, None),
    "dark": ("#05070C", "#10141D", ("#1A2030", "#121722", "#0C1018"), "#090C12", YELLOW, True, None),
    "white": ("#FFFFFF", "#EDF0F5", ("#DDE3EE", "#B9C4D8", "#8E9AB3"), "#E4E9F1", None, False, YELLOW),
}


def ridge(w, seed, y0, amp, rough=0.52, n=9):
    rnd = random.Random(seed)
    pts = [y0 + rnd.uniform(-amp, amp), y0 + rnd.uniform(-amp, amp)]
    for _ in range(n):
        new = []
        for i in range(len(pts) - 1):
            new += [pts[i], (pts[i] + pts[i + 1]) / 2 + rnd.uniform(-amp, amp)]
        new.append(pts[-1])
        pts = new
        amp *= rough
    step = w / (len(pts) - 1)
    return [(i * step, y) for i, y in enumerate(pts)]


def mix(a: str, b: str, t: float) -> str:
    """Blend colour a toward colour b by t (0..1)."""
    pa = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    pb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(pa, pb))


# Bryggene is known for its colours. The fronts use the house chart palette (a wallpaper-only use of it):
# ochre, brick, orange, green, navy, a brown mixed from brick and ochre, plus white fronts.
CHART_LIGHT = {"ochre": "#9F7102", "brick": "#9A2A25", "orange": "#BC5B02", "green": "#016B1A",
               "plum": "#8E2B6B", "cyan": "#0397BF", "navy": "#1D4DA3"}
CHART_DARK = {"ochre": "#BB8603", "brick": "#B9473F", "orange": "#D6722A", "green": "#288733",
              "plum": "#AB4785", "cyan": "#049FC9", "navy": "#3F71CB"}
ROW = ["ochre", "brick", "white", "brick", "orange", "white", "brown", "ochre", "brick", "navy", "white", "green",
       "ochre", "brown", "brick", "white", "orange", "navy"]   # as in the photos: ochre, ox-blood, white, brown, some green and blue-grey
CHART_LIGHT["brown"] = mix(mix(CHART_LIGHT["brick"], CHART_LIGHT["ochre"], 0.5), "#000000", 0.25)
CHART_DARK["brown"] = mix(mix(CHART_DARK["brick"], CHART_DARK["ochre"], 0.5), "#000000", 0.25)


def wharf_colours(kd):
    """(front colours in row order, roof, piles, day window colour or None)."""
    if kd == "white":
        fronts = ["#F4F1EA" if n == "white" else mix(CHART_LIGHT[n], "#FFFFFF", 0.22) for n in ROW]
        return fronts, "#4A5570", "#3A4256", "#FFFFFF"
    night = "#031634" if kd == "navy" else "#0C1018"
    fronts = [mix("#C9D1E0" if n == "white" else CHART_DARK[n], night, 0.58) for n in ROW]
    return fronts, mix(night, "#000000", 0.2), mix(night, "#000000", 0.35), None


def wharf(kd, x0, x1, water, k, seed, lights, far_water=None, far_scale=1.0):
    """Bryggene, the Trondheim river warehouses (after photos of the Nidelva): tall narrow fronts with the
    gable to the river, steep or bent (gambrel) roofs, a centre column of loading doors with a hoist hood,
    vertical board cladding, a grid of small windows, all on a dense row of wooden piles in the water.
    By day the windows are white frames; at night some are lit (they also feed the reflection streaks)."""
    walls, roof, pile, day_win = wharf_colours(kd)
    rnd = random.Random(seed)
    far_water = water if far_water is None else far_water
    parts = []   # (svg, base y), drawn far first so near fronts overlap far ones
    k0 = k
    x = x0
    i = 0
    while x < x1:
        f = max(0.0, min(1.0, (x - x0) / (x1 - x0)))       # 0 = near end, 1 = far end of the row
        sc = 1 - (1 - far_scale) * f
        k = k0 * sc
        base = water + (far_water - water) * f
        out = []
        pile_h = 70 * k
        big = i == 0 or rnd.random() < 0.15
        bw = (rnd.uniform(300, 380) if big else rnd.uniform(120, 210)) * k
        floors = rnd.choice([5, 6]) if big else rnd.choice([3, 4, 4, 5, 5, 6, 7])
        fh = 52 * k
        wall_h = floors * fh + 20 * k
        bottom = base - pile_h
        top = bottom - wall_h
        col = walls[i % len(walls)]
        out.append(f'<rect x="{x:.0f}" y="{top:.0f}" width="{bw:.0f}" height="{wall_h + 1:.0f}" fill="{col}"/>')
        if big or rnd.random() < 0.25:   # bent roof: steep lower part, shallow upper part
            mid_y = top - bw * 0.32
            out.append(f'<polygon points="{x - 8 * k:.0f},{top:.0f} {x + bw * 0.16:.0f},{mid_y:.0f} {x + bw * 0.5:.0f},{mid_y - bw * 0.16:.0f} '
                       f'{x + bw * 0.84:.0f},{mid_y:.0f} {x + bw + 8 * k:.0f},{top:.0f}" fill="{roof}"/>')
            apex = mid_y - bw * 0.16
            out.append(f'<polygon points="{x + 8 * k:.0f},{top:.0f} {x + bw * 0.2:.0f},{mid_y + 8 * k:.0f} {x + bw * 0.5:.0f},{apex + 18 * k:.0f} '
                       f'{x + bw * 0.8:.0f},{mid_y + 8 * k:.0f} {x + bw - 8 * k:.0f},{top:.0f}" fill="{col}"/>')
        else:                     # steep gable, about 50 degrees
            apex = top - bw * 0.62
            out.append(f'<polygon points="{x - 8 * k:.0f},{top + 4 * k:.0f} {x + bw / 2:.0f},{apex:.0f} {x + bw + 8 * k:.0f},{top + 4 * k:.0f}" fill="{roof}"/>')
            out.append(f'<polygon points="{x + 8 * k:.0f},{top + 4 * k:.0f} {x + bw / 2:.0f},{apex + 18 * k:.0f} {x + bw - 8 * k:.0f},{top + 4 * k:.0f}" fill="{col}"/>')
        # vertical board cladding
        for bx in range(int(x + 6 * k), int(x + bw), max(6, int(11 * k))):
            out.append(f'<line x1="{bx}" y1="{top:.0f}" x2="{bx}" y2="{bottom:.0f}" stroke="{roof}" stroke-width="{max(1, 1.5 * k):.1f}" opacity=".25"/>')
        # centre column of loading doors and the hoist hood at the top of the gable
        dw = bw * 0.16
        cx = x + bw / 2
        for fl in range(floors):
            fy = top + 20 * k + fl * fh
            out.append(f'<rect x="{cx - dw / 2:.0f}" y="{fy + 6 * k:.0f}" width="{dw:.0f}" height="{fh - 14 * k:.0f}" fill="{roof}"/>')
            if lights is not None and rnd.random() < 0.25:
                out.append(f'<rect x="{cx - dw / 2 + 3 * k:.0f}" y="{fy + 9 * k:.0f}" width="{dw - 6 * k:.0f}" height="{fh - 20 * k:.0f}" fill="{YELLOW}"/>')
                lights.append((cx, fy + 9 * k))
        hood_y = top - 26 * k
        out.append(f'<polygon points="{cx - dw * 0.8:.0f},{hood_y + 22 * k:.0f} {cx:.0f},{hood_y - 4 * k:.0f} {cx + dw * 0.8:.0f},{hood_y + 22 * k:.0f}" fill="{roof}"/>')
        out.append(f'<rect x="{cx - 3 * k:.0f}" y="{hood_y - 18 * k:.0f}" width="{6 * k:.0f}" height="{16 * k:.0f}" fill="{roof}"/>')
        # window grid either side of the door column
        ww, wh = max(5, 15 * k), max(6, 20 * k)
        cols = 3 if big else 2
        for fl in range(floors):
            fy = top + 20 * k + fl * fh + 12 * k
            for side in (-1, 1):
                for j in range(cols):
                    wx = cx + side * (dw / 2 + 12 * k + j * (ww + 14 * k)) - (ww if side < 0 else 0)
                    if not (x + 4 * k < wx < x + bw - ww - 4 * k):
                        continue
                    if day_win:
                        out.append(f'<rect x="{wx:.0f}" y="{fy:.0f}" width="{ww:.0f}" height="{wh:.0f}" fill="{day_win}" opacity=".9"/>')
                    elif lights is not None and rnd.random() < 0.35:
                        out.append(f'<rect x="{wx:.0f}" y="{fy:.0f}" width="{ww:.0f}" height="{wh:.0f}" fill="{YELLOW}"/>')
                        if rnd.random() < 0.3:
                            lights.append((wx + ww / 2, fy))
                    else:
                        out.append(f'<rect x="{wx:.0f}" y="{fy:.0f}" width="{ww:.0f}" height="{wh:.0f}" fill="{roof}"/>')
        # piles: a dense row in the water, with a beam on top
        out.append(f'<rect x="{x:.0f}" y="{bottom:.0f}" width="{bw:.0f}" height="{8 * k:.0f}" fill="{pile}"/>')
        px = x + 3 * k
        while px < x + bw - 6 * k:
            out.append(f'<rect x="{px:.0f}" y="{bottom:.0f}" width="{max(2, 6 * k):.0f}" height="{pile_h:.0f}" fill="{pile}"/>')
            px += 15 * k
        parts.append(("".join(out), base))
        x += bw + rnd.uniform(0, 6) * k
        i += 1
    return parts[::-1]


def fjord(g, w, h, cfg):
    kd = kind(g)
    sky0, sky1, ridges, water, lights, stars, sun = FJORD[kd]
    k = unit(w, h)
    portrait = h > w
    hz = (0.66 if not portrait else 0.64) * h
    amp = 0.19 * h if not portrait else 0.08 * h
    out = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{sky0}"/>'
           f'<stop offset="1" stop-color="{sky1}"/></linearGradient></defs>',
           f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
    seed = 50 if cfg.get("_bare") else 0   # the Duo left half gets its own sky and ridges
    rnd = random.Random(9 + seed)
    if stars:
        for _ in range(int(260 * w * h / (3840 * 2160))):
            x, y = rnd.uniform(0, w), rnd.uniform(0, hz * 0.7)
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rnd.choice([1.5, 2, 2.5, 3.5]) * k:.1f}" fill="#FFFFFF" '
                       f'opacity="{rnd.uniform(.25, .8):.2f}"/>')
    if sun:
        out.append(f'<circle cx="{0.70 * w:.0f}" cy="{(0.22 if not portrait else 0.40) * h:.0f}" r="{110 * k:.0f}" fill="{sun}"/>')
    bases = (0.38, 0.50, 0.60) if not portrait else (0.50, 0.56, 0.61)
    near = None
    for i, (col, base, a) in enumerate(zip(ridges, bases, (amp, amp * 0.72, amp * 0.36))):
        near = ridge(w, 11 + i + seed, base * h, a)
        pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in near)
        out.append(f'<polygon points="0,{hz:.0f} {pts} {w},{hz:.0f}" fill="{col}"/>')
    out.append(f'<rect y="{hz:.0f}" width="{w}" height="{h - hz:.0f}" fill="{water}"/>')
    mirror = " ".join(f"{x:.0f},{2 * hz - y:.0f}" for x, y in near)
    out.append(f'<polygon points="0,{hz:.0f} {mirror} {w},{hz:.0f}" fill="{ridges[-1]}" opacity=".35"/>')
    if sun:
        sx = 0.70 * w
        for i in range(6):
            bw = (280 - i * 36) * k
            out.append(f'<rect x="{sx - bw / 2:.0f}" y="{hz + (30 + i * 38) * k:.0f}" width="{bw:.0f}" height="{8 * k:.0f}" '
                       f'fill="{sun}" opacity="{.7 - i * .1:.2f}"/>')
    hw = 28 * k
    x = 0.12 * w
    while x < 0.74 * w:
        hh = rnd.uniform(30, 70) * k
        out.append(f'<rect x="{x:.0f}" y="{hz - hh:.0f}" width="{hw:.0f}" height="{hh:.0f}" fill="{ridges[-1]}"/>')
        if lights and rnd.random() < 0.55:
            wy = hz - hh + rnd.uniform(8 * k, max(9 * k, hh - 16 * k))
            out.append(f'<rect x="{x + 9 * k:.0f}" y="{wy:.0f}" width="{9 * k:.0f}" height="{10 * k:.0f}" fill="{lights}"/>')
            out.append(f'<rect x="{x + 10 * k:.0f}" y="{2 * hz - wy:.0f}" width="{7 * k:.0f}" '
                       f'height="{rnd.uniform(40, 120) * k:.0f}" fill="{lights}" opacity=".25"/>')
        x += (34 + rnd.uniform(-6, 6)) * k
    if cfg.get("_bare"):
        return "".join(out)
    # Bryggene: the warehouse row recedes along the river: big near fronts, smaller far ones toward the horizon
    near = hz + (0.09 if not portrait else 0.06) * h
    far = hz + 0.008 * h
    wlights = [] if lights else None
    x0, x1 = ((0.40 * w, 1.04 * w) if not portrait else (-0.08 * w, 1.10 * w))
    parts = wharf(kd, x0, x1, near, k * (1.0 if not portrait else 1.1), 77, wlights, far, 0.45)
    wcol = FJORD[kd][3]
    refl = "".join(f'<g transform="matrix(1 0 0 -1 0 {2 * base:.0f})">{svg}</g>' for svg, base in parts)
    out.append(f'<defs><clipPath id="wh"><rect y="{far:.0f}" width="{w}" height="{h - far:.0f}"/></clipPath></defs>'
               f'<g clip-path="url(#wh)" opacity=".30">{refl}</g>')
    rnd2 = random.Random(31)
    for lx, ly in (wlights or []):
        out.append(f'<rect x="{lx - 4 * k:.0f}" y="{near + (near - ly) * 0.9:.0f}" width="{6 * k:.0f}" '
                   f'height="{rnd2.uniform(50, 160) * k:.0f}" fill="{YELLOW}" opacity=".22"/>')
    yy, gap = far + 8 * k, 8 * k
    while yy < h:
        out.append(f'<rect y="{yy:.0f}" width="{w}" height="{max(1, 2.5 * k):.1f}" fill="{wcol}" opacity=".55"/>')
        yy += gap
        gap *= 1.07
    out.append("".join(svg for svg, _ in parts))
    cap = cfg["fjord_day"] if kd == "white" else cfg["fjord_night"]
    if portrait:
        fs = 0.03 * w
        svg, lx, bottom, _ = lockup_low_left(g, w, h, extra=2.2 * fs)
        out += [svg, text(lx, bottom + 2.2 * fs, cap, fs, g.mark, spacing=0.09)]
    else:
        svg, lx, bottom, _ = lockup_low_left(g, w, h)
        out += [svg, text(w - lx, bottom, cap, 38 * k, g.mark, anchor="end", spacing=0.09)]
    return "".join(out)


BOLD = {"split": split, "letterpress": letterpress, "emboss": emboss, "city": city,
        "blueprint": blueprint, "fjord": fjord}
