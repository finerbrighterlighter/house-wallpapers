"""Place scenes: Bangkok, Yangon, Mandalay, Bagan, Pyinmana (owner request, 2026-12-07).

Each scene = landmark + one life element + one weather or sky element (at most 3 extras).
Day (white ground): the landmarks read first. Night (navy, dark): the lights read first.
Building shapes follow reference photos (Wikimedia Commons), see the design notes:
  Shwedagon: stepped octagonal terraces, a bell that flows into a ring stack, banana bud, hti,
             platform shrines, on a tree-covered hill.
  Bagan:     stupas on square stepped terraces (Shwesandaw type); temples with a block body,
             corner spires and a notched spire (Ananda type).
  Mandalay:  low wall with pointed merlons, gate pavilions (white stepped plinth, open post hall,
             tight roof tiers with upturned eaves, gold spire), the cone of Mandalay Hill.
  Bangkok:   Wat Arun from the Chao Phraya: slim terraced central prang with a corn-cob tip and trident,
             four satellites, porcelain flecks by day, floodlit gold at night; halls with orange roofs.
  Pyinmana:  Shan Lake: a green three-tier pavilion low on the water, a white-railed walkway, water buffalo.
The Trondheim fjord stays in bold.py as it is (owner: no extras there).

A style takes (g, w, h, cfg) like the others. Portrait canvases get the phone layout: the landmark
sits near the centre, below the clock zone. cfg["_bare"] draws only sky and water (Duo left half).
"""
import math
import random
import re

from marks import YELLOW, WHITE, lockup_low_left, text
from bold import kind, ridge, unit, mix, CHART_LIGHT, CHART_DARK

THEMES = {
    "navy": dict(sky=("#00122F", "#001D52"), far="#0A2C6B", mid="#062253", near="#031634", water="#00163F",
                 glow="#1D4DA3", night=True, ink=WHITE),
    "dark": dict(sky=("#05070C", "#10141D"), far="#1A2030", mid="#121722", near="#0C1018", water="#090C12",
                 glow="#2A3142", night=True, ink=WHITE),
    "white": dict(sky=("#FFFFFF", "#EDF0F5"), far="#DDE3EE", mid="#B9C4D8", near="#8E9AB3", water="#E4E9F1",
                  glow="#FFFFFF", night=False, ink="#00205B"),
}


# ---------------------------------------------------------------- small helpers

def pal(c, name, day=0.22, night=0.58):
    """A chart-palette colour for a real colour of the place (wallpaper-only use, as for Bryggene).
    Day: the light-ground chart colour softened toward white. Night: the dark-ground chart colour
    pulled toward the night shade, so the lights stay the brightest things."""
    if c.night:
        return mix(CHART_DARK[name], c.t["near"], night)
    return mix(CHART_LIGHT[name], "#FFFFFF", day)


def P(pts):
    return " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)


def poly(pts, fill, extra=""):
    return f'<polygon points="{P(pts)}" fill="{fill}"{extra}/>'


def sym(cx, half):
    """Mirror (half-width, y) pairs, bottom to top, into a closed outline."""
    return [(cx - hw, y) for hw, y in half] + [(cx + hw, y) for hw, y in reversed(half)]


class Ctx:
    """Canvas facts shared by the scene parts."""

    def __init__(self, g, w, h, cfg, seed):
        self.w, self.h, self.cfg = w, h, cfg
        self.t = THEMES[kind(g)]
        self.g = g
        self.k = unit(w, h)
        self.portrait = h > w
        self.hz = (0.64 if self.portrait else 0.68) * h
        self.rnd = random.Random(seed)
        self.night = self.t["night"]


# ---------------------------------------------------------------- shapes (from the reference study)

def shwedagon(cx, base, h, fill, tip=YELLOW):
    b = h * 0.78
    pts, y = [], base
    for i in range(6):
        hw = b / 2 * (1 - i * 0.075)
        pts += [(hw, y), (hw, y - h * 0.035)]
        y -= h * 0.035
    bw = b / 2 * 0.50
    for t in [i / 8 for i in range(9)]:
        pts.append((bw * (1 - 0.42 * t ** 1.8), y - h * 0.12 * t))
    y -= h * 0.12
    rw = bw * 0.58
    for i in range(8):
        w0 = rw * (1 - 0.62 * ((i + 1) / 8) ** 0.8)
        pts += [(w0 * 1.06, y), (w0, y - h * 0.028)]
        y -= h * 0.028
    bud = pts[-1][0] / 0.42 * 0.42
    pts.append((bud * 1.1, y))
    for t in [i / 10 for i in range(11)]:
        pts.append((bud * math.sin(math.pi * (0.25 + 0.75 * t)) * (1 - 0.6 * t), y - h * 0.17 * t))
    y -= h * 0.17
    return (poly(sym(cx, pts), fill) + poly([(cx - h * 0.012, y + 4), (cx + h * 0.012, y + 4), (cx, y - h * 0.05)], tip)
            + f'<line x1="{cx:.0f}" y1="{y - h * 0.05:.0f}" x2="{cx:.0f}" y2="{base - h:.0f}" stroke="{tip}" '
              f'stroke-width="{max(2, h * 0.006):.1f}"/>')


def shrine(cx, base, h, fill):
    return poly(sym(cx, [(h * 0.22, base), (h * 0.22, base - h * 0.25), (h * 0.16, base - h * 0.3),
                         (h * 0.12, base - h * 0.5), (h * 0.05, base - h * 0.7), (h * 0.015, base - h)]), fill)


def village_stupa(cx, base, h, fill, tip=YELLOW):
    pts = [(h * 0.40, base), (h * 0.40, base - h * 0.05), (h * 0.34, base - h * 0.05), (h * 0.34, base - h * 0.10),
           (h * 0.28, base - h * 0.10), (h * 0.28, base - h * 0.15)]
    y = base - h * 0.15
    for t in [i / 8 for i in range(9)]:
        pts.append((h * 0.25 * (1 - 0.45 * t ** 1.8), y - h * 0.20 * t))
    y -= h * 0.20
    for i in range(5):
        w0 = h * 0.14 * (1 - i * 0.13)
        pts += [(w0, y), (w0 * 0.95, y - h * 0.045)]
        y -= h * 0.045
    for t in [i / 8 for i in range(9)]:
        pts.append((h * 0.06 * math.sin(math.pi * (0.25 + 0.75 * t)) * (1 - 0.6 * t), y - h * 0.2 * t))
    y -= h * 0.2
    return poly(sym(cx, pts), fill) + (f'<line x1="{cx:.0f}" y1="{y:.0f}" x2="{cx:.0f}" y2="{base - h:.0f}" '
                                       f'stroke="{tip}" stroke-width="{max(2, h * 0.012):.1f}"/>')


def bagan_stupa(cx, base, h, fill):
    pts, y = [], base
    for i in range(5):
        hw = h * (0.48 - i * 0.07)
        pts += [(hw, y), (hw, y - h * 0.065)]
        y -= h * 0.065
    pts += [(h * 0.17, y), (h * 0.17, y - h * 0.04)]
    y -= h * 0.04
    pts += [(h * 0.15, y), (h * 0.14, y - h * 0.12)]
    y -= h * 0.12
    for i in range(6):
        w0 = h * 0.12 * (1 - i * 0.15)
        pts += [(w0, y), (w0 * 0.9, y - h * 0.05)]
        y -= h * 0.05
    pts.append((h * 0.008, base - h))
    return poly(sym(cx, pts), fill)


def bagan_temple(cx, base, h, fill):
    bw = h * 0.95
    out = [f'<rect x="{cx - bw / 2:.0f}" y="{base - h * 0.30:.0f}" width="{bw:.0f}" height="{h * 0.30:.0f}" fill="{fill}"/>']
    for dx, sh in ((-0.45, 0.16), (0.45, 0.16), (-0.22, 0.11), (0.22, 0.11)):
        out.append(shrine(cx + dx * bw, base - h * 0.30, h * sh, fill))
    pts, y = [], base - h * 0.30
    for i in range(3):
        hw = h * (0.36 - i * 0.06)
        pts += [(hw, y), (hw, y - h * 0.05)]
        y -= h * 0.05
    for i in range(9):
        hw = h * 0.20 * math.cos(i / 9 * math.pi / 2) ** 0.8
        pts += [(hw, y), (hw * 0.86, y)]
        y -= h * 0.042
        pts.append((hw * 0.86, y))
    pts.append((h * 0.01, base - h))
    out.append(poly(sym(cx, pts), fill))
    return "".join(out)


def pyatthat(cx, base, h, fill, tiers=5, plinth=None):
    out = []
    pw = h * 0.42
    out.append(poly(sym(cx, [(pw * 0.62, base), (pw * 0.62, base - h * 0.08), (pw * 0.55, base - h * 0.08),
                             (pw * 0.55, base - h * 0.14)]), plinth or fill))
    y = base - h * 0.14
    for k in range(5):
        x = cx - pw * 0.45 + k * pw * 0.225
        out.append(f'<rect x="{x - h * 0.008:.0f}" y="{y - h * 0.10:.0f}" width="{h * 0.016:.0f}" height="{h * 0.10:.0f}" fill="{fill}"/>')
    y -= h * 0.10
    for i in range(tiers):
        rw = pw * (0.80 - i * (0.62 / tiers))
        rh = h * 0.045
        tip = rw * 0.20
        out.append(poly([(cx - rw - tip, y - rh * 1.1), (cx - rw, y), (cx + rw, y), (cx + rw + tip, y - rh * 1.1),
                         (cx + rw * 0.7, y - rh * 0.6), (cx + rw * 0.45, y - rh), (cx - rw * 0.45, y - rh),
                         (cx - rw * 0.7, y - rh * 0.6)], fill))
        y -= rh
        nw = rw * 0.42
        out.append(f'<rect x="{cx - nw:.0f}" y="{y - h * 0.014:.0f}" width="{2 * nw:.0f}" height="{h * 0.015:.0f}" fill="{fill}"/>')
        y -= h * 0.014
    out.append(poly([(cx - h * 0.025, y), (cx + h * 0.025, y), (cx, base - h * 0.93)], fill))
    out.append(poly([(cx - h * 0.012, base - h * 0.90), (cx + h * 0.012, base - h * 0.90), (cx, base - h)], YELLOW))
    return "".join(out)


def palace_wall(x0, x1, top, base, fill):
    out = [f'<rect x="{x0:.0f}" y="{top:.0f}" width="{x1 - x0:.0f}" height="{base - top:.0f}" fill="{fill}"/>']
    mw = (base - top) * 0.32
    x = x0
    while x < x1:
        out.append(poly([(x, top), (x, top - mw * 0.7), (x + mw / 2, top - mw * 1.25), (x + mw, top - mw * 0.7), (x + mw, top)], fill))
        x += mw * 1.8
    return "".join(out)


def tree(x, base, r, fill):
    return (f'<circle cx="{x:.0f}" cy="{base - r:.0f}" r="{r:.0f}" fill="{fill}"/>'
            f'<circle cx="{x - r * 0.7:.0f}" cy="{base - r * 0.6:.0f}" r="{r * 0.7:.0f}" fill="{fill}"/>'
            f'<circle cx="{x + r * 0.7:.0f}" cy="{base - r * 0.6:.0f}" r="{r * 0.75:.0f}" fill="{fill}"/>')


def tower(c, x, w, h, fill, lights):
    """Tower block; at night some windows are lit (and some lights go into the reflection)."""
    k = c.k
    out = [f'<rect x="{x:.0f}" y="{c.hz - h:.0f}" width="{w:.0f}" height="{h:.0f}" fill="{fill}"/>']
    if c.night:
        sx, sy = max(8, 18 * k), max(10, 22 * k)
        wy = c.hz - h + 14 * k
        while wy < c.hz - 10 * k:
            wx = x + 8 * k
            while wx < x + w - 10 * k:
                if c.rnd.random() < 0.16:
                    out.append(f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{max(3, 8 * k):.0f}" height="{max(4, 10 * k):.0f}" '
                               f'fill="{YELLOW}" opacity="{c.rnd.uniform(.5, 1):.2f}"/>')
                    if c.rnd.random() < 0.15:
                        lights.append((wx + 4 * k, wy))
                wx += sx
            wy += sy
    return "".join(out)


def moon(c, cx, cy, r):
    return (f'<defs><mask id="moon"><rect width="{c.w}" height="{c.h}" fill="#000"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="#fff"/>'
            f'<circle cx="{cx + r * 0.45:.0f}" cy="{cy - r * 0.15:.0f}" r="{r * 0.92:.0f}" fill="#000"/></mask></defs>'
            f'<rect width="{c.w}" height="{c.h}" fill="#FFFFFF" mask="url(#moon)"/>')


def sun(c, cx, cy, r=110):
    return f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r * c.k:.0f}" fill="{YELLOW}"/>'


def birds(c, x0, y0, n, fill):
    out = []
    for i in range(n):
        x, y, s = x0 + c.rnd.uniform(-1, 1) * 260 * c.k, y0 + c.rnd.uniform(-1, 1) * 120 * c.k, c.rnd.uniform(14, 24) * c.k
        out.append(f'<path d="M{x - s:.0f},{y - s * 0.4:.0f} Q{x - s * 0.4:.0f},{y - s * 0.5:.0f} {x:.0f},{y:.0f} '
                   f'Q{x + s * 0.4:.0f},{y - s * 0.5:.0f} {x + s:.0f},{y - s * 0.4:.0f}" stroke="{fill}" '
                   f'stroke-width="{max(2, 3 * c.k):.1f}" fill="none"/>')
    return "".join(out)


def cumulus(c, cx, base, w, h, top, shade, seed=2, sun_left=True):
    """Monsoon cumulus: three towers of billows on one flat base. Each billow is drawn twice:
    first in the shade colour (shifted away from the sun), then in the lit colour, so every
    lobe gets a shaded rim on the far side. A clip cuts the flat base."""
    rnd = random.Random(seed)
    d = (1 if sun_left else -1) * w * 0.018
    puffs = []
    for tx, th, tw in ((-0.22, 0.55, 0.30), (0.02, 1.0, 0.36), (0.25, 0.70, 0.30)):
        x0 = cx + tx * w
        n = 9
        for i in range(n):
            f = i / (n - 1)
            r = w * tw * (0.42 - 0.24 * f) * rnd.uniform(0.85, 1.1)
            x = x0 + rnd.uniform(-0.5, 0.5) * w * tw * 0.5 * (1 - 0.6 * f)
            y = base - r * 0.5 - f * h * th
            puffs.append((x, y, r))
    for x0 in (-0.36, -0.10, 0.12, 0.36):   # skirt of low billows along the base
        puffs.append((cx + x0 * w, base - w * 0.05, w * rnd.uniform(0.07, 0.10)))
    cid = f"cl{seed}"
    shade_layer = "".join(f'<circle cx="{x + d:.0f}" cy="{y + abs(d):.0f}" r="{r:.0f}"/>' for x, y, r in puffs)
    lit_layer = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * 0.97:.0f}"/>' for x, y, r in puffs)
    return (f'<defs><clipPath id="{cid}"><rect x="{cx - w:.0f}" y="{base - 2 * h - w:.0f}" width="{2 * w:.0f}" '
            f'height="{2 * h + w:.0f}"/></clipPath></defs>'
            f'<g clip-path="url(#{cid})"><g fill="{shade}">{shade_layer}</g><g fill="{top}">{lit_layer}</g></g>')


def cyclist(x, ground, s, fill):
    r = 0.32 * s
    return (f'<g stroke="{fill}" stroke-width="{s * 0.05:.1f}" fill="none" stroke-linecap="round">'
            f'<circle cx="{x:.0f}" cy="{ground - r:.0f}" r="{r:.0f}"/><circle cx="{x + 1.6 * r:.0f}" cy="{ground - r:.0f}" r="{r:.0f}"/>'
            f'<polyline points="{P([(x, ground - r), (x + 0.6 * r, ground - 2.0 * r), (x + 1.6 * r, ground - r), (x + 0.9 * r, ground - r), (x + 0.6 * r, ground - 2.0 * r)])}"/>'
            f'<polyline points="{P([(x + 0.6 * r, ground - 2.1 * r), (x + 0.9 * r, ground - 3.2 * r), (x + 1.5 * r, ground - 2.3 * r)])}"/></g>'
            f'<circle cx="{x + 0.95 * r:.0f}" cy="{ground - 3.6 * r:.0f}" r="{r * 0.38:.0f}" fill="{fill}"/>')


def boat(x, y, s, fill, light=None, wake=True):
    out = [f'<path d="M{x:.0f},{y:.0f} l{s:.0f},0 l{s * 0.14:.0f},{-s * 0.10:.0f} l{-s * 1.26:.0f},{s * 0.02:.0f} z" fill="{fill}"/>',
           f'<rect x="{x + s * 0.45:.0f}" y="{y - s * 0.16:.0f}" width="{s * 0.08:.0f}" height="{s * 0.08:.0f}" fill="{fill}"/>',
           f'<circle cx="{x + s * 0.49:.0f}" cy="{y - s * 0.20:.0f}" r="{s * 0.05:.0f}" fill="{fill}"/>']
    if light:
        out.append(f'<circle cx="{x + s * 0.9:.0f}" cy="{y - s * 0.08:.0f}" r="{max(3, s * 0.03):.0f}" fill="{light}"/>')
    if wake:
        for i in range(3):
            out.append(f'<line x1="{x - s * (0.25 + i * 0.3):.0f}" y1="{y + s * (0.04 + i * 0.03):.0f}" x2="{x - s * (0.05 + i * 0.3):.0f}" '
                       f'y2="{y + s * (0.04 + i * 0.03):.0f}" stroke="{fill}" stroke-width="{max(2, s * 0.012):.1f}" opacity="{.5 - i * .14:.2f}"/>')
    return "".join(out)


def ox_cart(x, ground, s, fill, light=None):
    """Side view: an ox, the yoke pole and a two-wheeled cart with a curved hood."""
    out = [f'<ellipse cx="{x:.0f}" cy="{ground - s * 0.55:.0f}" rx="{s * 0.38:.0f}" ry="{s * 0.2:.0f}" fill="{fill}"/>',
           f'<ellipse cx="{x + s * 0.42:.0f}" cy="{ground - s * 0.6:.0f}" rx="{s * 0.12:.0f}" ry="{s * 0.09:.0f}" fill="{fill}"/>']
    for dx in (-0.28, -0.18, 0.18, 0.28):
        out.append(f'<rect x="{x + dx * s - s * 0.025:.0f}" y="{ground - s * 0.45:.0f}" width="{s * 0.05:.0f}" height="{s * 0.45:.0f}" fill="{fill}"/>')
    out.append(f'<line x1="{x - s * 0.1:.0f}" y1="{ground - s * 0.7:.0f}" x2="{x - s * 0.9:.0f}" y2="{ground - s * 0.55:.0f}" stroke="{fill}" stroke-width="{s * 0.04:.1f}"/>')
    out.append(f'<path d="M{x - s * 1.5:.0f},{ground - s * 0.55:.0f} L{x - s * 0.85:.0f},{ground - s * 0.55:.0f} '
               f'L{x - s * 0.85:.0f},{ground - s * 0.85:.0f} Q{x - s * 1.18:.0f},{ground - s * 1.15:.0f} {x - s * 1.5:.0f},{ground - s * 0.85:.0f} Z" fill="{fill}"/>')
    out.append(f'<circle cx="{x - s * 1.17:.0f}" cy="{ground - s * 0.30:.0f}" r="{s * 0.30:.0f}" fill="none" stroke="{fill}" stroke-width="{s * 0.06:.1f}"/>')
    if light:
        out.append(f'<circle cx="{x - s * 0.85:.0f}" cy="{ground - s * 0.9:.0f}" r="{max(3, s * 0.05):.0f}" fill="{light}"/>')
    return "".join(out)


# ---------------------------------------------------------------- scene frame

def glow(c, height=0.25, strength=0.45):
    return (f'<defs><linearGradient id="glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c.t["glow"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{c.t["glow"]}" stop-opacity="{strength}"/></linearGradient></defs>'
            f'<rect y="{c.hz - height * c.h:.0f}" width="{c.w}" height="{height * c.h:.0f}" fill="url(#glow)"/>')


def sky(c, stars=True):
    out = [f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c.t["sky"][0]}"/>'
           f'<stop offset="1" stop-color="{c.t["sky"][1]}"/></linearGradient></defs>'
           f'<rect width="{c.w}" height="{c.h}" fill="url(#sky)"/>']
    if c.night and stars:
        rnd = random.Random(9)
        for _ in range(int(240 * c.w * c.h / (3840 * 2160))):
            out.append(f'<circle cx="{rnd.uniform(0, c.w):.0f}" cy="{rnd.uniform(0, c.hz * 0.6):.0f}" '
                       f'r="{rnd.choice([1.5, 2, 2.5, 3.5]) * c.k:.1f}" fill="#FFFFFF" opacity="{rnd.uniform(.25, .8):.2f}"/>')
    return "".join(out)


GOLD_WATER = "#C9A227"   # gold seen in dark water: a warm tone, not yellow at low opacity (that turns olive)


def gold_only(svg):
    """Keep only the yellow parts of a skyline (fills and strokes); everything else becomes invisible."""
    svg = re.sub(r'fill="(?!#FFDC00)#[0-9A-Fa-f]{6}"', 'fill="none"', svg)
    svg = re.sub(r'stroke="(?!#FFDC00)#[0-9A-Fa-f]{6}"', 'stroke="none"', svg)
    return svg.replace("#FFDC00", GOLD_WATER)


def reflect(c, sil_id, lights=(), ground=None, sil=""):
    """Water (or plain ground) below the horizon. On water: a faint mirror of the skyline, a warmer mirror
    of its gold parts, light streaks, and ripple lines that break the mirror up."""
    if ground:
        return f'<rect y="{c.hz:.0f}" width="{c.w}" height="{c.h - c.hz:.0f}" fill="{ground}"/>'
    flip = f'matrix(1 0 0 -1 0 {2 * c.hz:.0f})'
    out = [f'<rect y="{c.hz:.0f}" width="{c.w}" height="{c.h - c.hz:.0f}" fill="{c.t["water"]}"/>',
           f'<defs><clipPath id="wclip"><rect y="{c.hz:.0f}" width="{c.w}" height="{c.h - c.hz:.0f}"/></clipPath></defs>',
           f'<g clip-path="url(#wclip)"><g opacity=".30"><use href="#{sil_id}" transform="{flip}"/></g>']
    if c.night and "#FFDC00" in sil:
        out.append(f'<g opacity=".55" transform="{flip}">{gold_only(sil)}</g>')
    out.append("</g>")
    rnd = random.Random(5)
    for x, y in lights:
        out.append(f'<rect x="{x - 3 * c.k:.0f}" y="{2 * c.hz - y:.0f}" width="{max(2, 6 * c.k):.0f}" '
                   f'height="{rnd.uniform(40, 140) * c.k:.0f}" fill="{YELLOW}" opacity=".22"/>')
    y, gap = c.hz + 10 * c.k, 9 * c.k
    while y < c.h:
        out.append(f'<rect y="{y:.0f}" width="{c.w}" height="{max(1, 2.5 * c.k):.1f}" fill="{c.t["water"]}" opacity=".55"/>')
        y += gap
        gap *= 1.07
    return "".join(out)


def sign(c, caption):
    if not caption:
        return lockup_low_left(c.g, c.w, c.h)[0]
    if c.portrait:
        fs = 0.03 * c.w
        svg, lx, bottom, _ = lockup_low_left(c.g, c.w, c.h, extra=2.2 * fs)
        return svg + text(lx, bottom + 2.2 * fs, caption, fs, c.t["ink"], spacing=0.09)
    svg, lx, bottom, _ = lockup_low_left(c.g, c.w, c.h)
    return svg + text(c.w - lx, bottom, caption, 38 * c.k, c.t["ink"], anchor="end", spacing=0.09)


def frame(c, name, back, sil, front, lights=(), ground=None, bare_back=""):
    """sky -> back (sun, moon, clouds, far hills) -> skyline (reflected) -> water -> front -> sign.
    Bare (Duo left half): sky, bare_back (only what must match across the crease, e.g. the horizon glow), water."""
    if c.cfg.get("_bare"):
        return sky(c) + bare_back + reflect(c, "", ground=ground or c.t["water"])
    cap = c.cfg.get("scenes", {}).get(name, {}).get("night" if c.night else "day", "")   # empty = lockup only
    return (sky(c) + back + f'<g id="sil-{name}">{sil}</g>' + reflect(c, f"sil-{name}", lights, ground, sil) + front
            + sign(c, cap))


# ---------------------------------------------------------------- scenes

def yangon(g, w, h, cfg):
    c = Ctx(g, w, h, cfg, 4)
    t, k, hz, rnd = c.t, c.k, c.hz, c.rnd
    fx = 0.50 * w if c.portrait else 0.62 * w
    hill_h, half = 380 * k, 1150 * k
    sil = []
    pts = [(fx - half, hz)]
    for i in range(61):
        f = i / 60
        y = hz - hill_h * min(1.0, 1.5 * math.sin(math.pi * f)) ** 1.2
        pts.append((fx - half + 2 * half * f, y))
    pts.append((fx + half, hz))
    hill = pal(c, "green", 0.45, 0.72)
    sil.append(poly(pts, hill))
    for i in range(46):          # tree canopy lumps along the slope
        f = rnd.uniform(0.04, 0.96)
        y = hz - hill_h * min(1.0, 1.5 * math.sin(math.pi * f)) ** 1.2
        sil.append(f'<circle cx="{fx - half + 2 * half * f:.0f}" cy="{y + 10 * k:.0f}" r="{rnd.uniform(36, 70) * k:.0f}" fill="{hill}"/>')
    top = hz - hill_h
    sil.append(f'<rect x="{fx - 520 * k:.0f}" y="{top - 14 * k:.0f}" width="{1040 * k:.0f}" height="{70 * k:.0f}" fill="{t["mid"] if c.night else "#F4F1EA"}"/>')
    for i in range(16):
        x = fx - 500 * k + (i + 0.5) * 1000 * k / 16
        if abs(x - fx) < 260 * k:
            continue
        col = YELLOW if (c.night and i % 3 == 0) else t["near"]
        sil.append(shrine(x, top - 12 * k, rnd.uniform(0.05, 0.10) * 2160 * k, col))
    sil.append(shwedagon(fx, top - 10 * k, 0.34 * 2160 * k, YELLOW))
    for i in range(int(50 * w / 3840) + 8):
        sil.append(tree(rnd.uniform(0, w), hz - 6 * k, rnd.uniform(20, 56) * k, pal(c, "green", 0.15, 0.62)))
    lights = []
    if not c.portrait:
        x = 0.0
        while x < fx - half:
            tw = rnd.uniform(60, 140) * k
            sil.insert(0, tower(c, x, tw, rnd.uniform(0.03, 0.09) * 2160 * k, t["far"], lights))
            x += tw + rnd.uniform(10, 40) * k
    # life: the Kandawgyi boardwalk with lamps, lily pads in front
    by = hz + 0.05 * h
    front = [f'<rect x="0" y="{by:.0f}" width="{w}" height="{10 * k:.0f}" fill="{t["near"]}"/>']
    x = 20 * k
    while x < w:
        front.append(f'<rect x="{x:.0f}" y="{by:.0f}" width="{6 * k:.0f}" height="{40 * k:.0f}" fill="{t["near"]}"/>')
        if c.night and int(x / (60 * k)) % 4 == 0:
            front.append(f'<circle cx="{x:.0f}" cy="{by - 18 * k:.0f}" r="{max(3, 6 * k):.0f}" fill="{YELLOW}"/>')
            lights.append((x, by - 18 * k))
        x += 60 * k
    for i in range(18):
        px, py = rnd.uniform(0, w), rnd.uniform(hz + 0.12 * h, h * 0.97)
        front.append(f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{rnd.uniform(20, 46) * k:.0f}" ry="{rnd.uniform(6, 12) * k:.0f}" fill="{t["mid"]}" opacity=".8"/>')
    if c.night:
        back = moon(c, 0.20 * w if not c.portrait else 0.78 * w, (0.20 if not c.portrait else 0.40) * h, 90 * k)
    else:
        back = sun(c, 0.22 * w, (0.42 if c.portrait else 0.26) * h) + birds(c, 0.30 * w, (0.45 if c.portrait else 0.32) * h, 6, t["near"])
    return frame(c, "yangon", back, "".join(sil), "".join(front), lights)


def mandalay(g, w, h, cfg):
    c = Ctx(g, w, h, cfg, 6)
    t, k, hz, rnd = c.t, c.k, c.hz, c.rnd
    sil = []
    hx = 0.72 * w if c.portrait else 0.80 * w
    htop = hz - 520 * k
    sil.append(poly([(hx - 600 * k, hz), (hx - 240 * k, hz - 260 * k), (hx - 60 * k, htop + 10 * k), (hx, htop),
                     (hx + 70 * k, htop + 14 * k), (hx + 300 * k, hz - 220 * k), (hx + 680 * k, hz)], t["far"]))
    sil.append(village_stupa(hx, htop + 2 * k, 86 * k, t["far"]))
    for i in range(int(40 * w / 3840) + 6):
        sil.append(tree(rnd.uniform(0, w), hz - 108 * k, rnd.uniform(30, 70) * k, pal(c, "green", 0.40, 0.70)))
    bank = 48 * k
    wall_top = hz - 108 * k
    sil.append(palace_wall(0, w, wall_top, hz - bank, pal(c, "brick", 0.15, 0.62)))
    pav = pal(c, "brown", 0.05, 0.5)
    spots = ((0.25, 0.24), (0.68, 0.30)) if c.portrait else ((0.12, 0.26), (0.42, 0.30), (0.70, 0.22))
    for bx, hh in spots:
        sil.append(pyatthat(bx * w, wall_top + 40 * k, hh * 2160 * k, pav, 5 if hh < 0.28 else 7,
                            plinth="#FFFFFF" if not c.night else t["mid"]))
    sil.append(f'<rect y="{hz - bank:.0f}" width="{w}" height="{bank:.0f}" fill="{"#FFFFFF" if not c.night else t["far"]}"/>')
    lights = []
    if c.night:
        n = max(6, int(14 * w / 3840))
        for i in range(n):
            lx = (i + 0.5) * w / n
            sil.append(f'<circle cx="{lx:.0f}" cy="{wall_top + 26 * k:.0f}" r="{max(3, 6 * k):.0f}" fill="{YELLOW}"/>')
            lights.append((lx, wall_top + 26 * k))
    mist = (f'<rect y="{hz:.0f}" width="{w}" height="{0.035 * h:.0f}" fill="#FFFFFF" opacity="{0.10 if c.night else 0.75}"/>'
            f'<rect y="{hz + 0.035 * h:.0f}" width="{w}" height="{0.03 * h:.0f}" fill="#FFFFFF" opacity="{0.05 if c.night else 0.35}"/>')
    life = cyclist((0.40 if c.portrait else 0.30) * w, hz - 4 * k, 170 * k, t["near"] if c.night else "#5A6785")
    life += boat(0.56 * w, hz + 0.16 * h, 170 * k, t["near"], YELLOW if c.night else None)
    if c.night:
        back = moon(c, (0.22 if not c.portrait else 0.25) * w, (0.22 if not c.portrait else 0.40) * h, 90 * k)
    else:
        cx = 0.25 * w if not c.portrait else 0.35 * w
        back = (cumulus(c, cx, hz - 0.17 * h, (0.30 * w if not c.portrait else 0.75 * w), (0.26 if not c.portrait else 0.14) * h,
                        "#F2F4F8", "#DDE3EE", sun_left=False)
                + sun(c, (0.56 if not c.portrait else 0.75) * w, (0.22 if not c.portrait else 0.40) * h))
    return frame(c, "mandalay", back, "".join(sil), mist + life, lights)


def bagan(g, w, h, cfg):
    c = Ctx(g, w, h, cfg, 12)
    t, k, hz, rnd = c.t, c.k, c.hz, c.rnd
    back = []
    if c.night:
        back.append(moon(c, 0.78 * w, (0.20 if not c.portrait else 0.40) * h, 90 * k))
        back.append(glow(c, 0.22, 0.6))
    else:
        back.append(sun(c, 0.70 * w, (0.48 if c.portrait else 0.42) * h, 150))
        y0, y1 = (0.36, 0.52) if c.portrait else (0.10, 0.42)
        for i in range(max(5, int(9 * w / 3840))):
            bx, by, r = rnd.uniform(0.05, 0.95) * w, rnd.uniform(y0, y1) * h, rnd.uniform(28, 60) * k
            col = YELLOW if i % 3 == 0 else t["mid"]
            back.append(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{r:.0f}" fill="{col}"/>'
                        + poly([(bx - r * 0.7, by + r * 0.6), (bx + r * 0.7, by + r * 0.6), (bx + r * 0.15, by + r * 1.25), (bx - r * 0.15, by + r * 1.25)], col)
                        + f'<rect x="{bx - r * 0.15:.0f}" y="{by + r * 1.3:.0f}" width="{r * 0.3:.0f}" height="{r * 0.22:.0f}" fill="{t["near"]}"/>')
        back.append(f'<rect y="{hz - 0.10 * h:.0f}" width="{w}" height="{0.10 * h:.0f}" fill="#FFFFFF" opacity=".35"/>')
    sil, lights = [], []
    brick_near = pal(c, "brick", 0.10, 0.55)
    brick_mid = mix(pal(c, "orange", 0.30, 0.62), brick_near, 0.4)
    rows = [(hz - 0.08 * h, 0.05, t["far"], 22), (hz - 0.05 * h, 0.09, brick_mid, 12), (hz, 0.20, brick_near, 6)]
    lit = 0
    for base, size, col, n in rows:
        n = max(3, int(n * w / 3840))
        for i in range(n):
            x = rnd.uniform(0, w)
            hh = size * 2160 * k * rnd.uniform(0.6, 1.3)
            fill = col
            if c.night and col != t["far"] and lit < (2 if c.portrait else 4) and rnd.random() < 0.5:
                fill, lit = YELLOW, lit + 1       # floodlit temples: the night lights
            sil.append(bagan_stupa(x, base, hh, fill) if rnd.random() < 0.5 else bagan_temple(x, base, hh * 0.9, fill))
            if c.night and rnd.random() < 0.5:
                sil.append(f'<circle cx="{x:.0f}" cy="{base - 6 * k:.0f}" r="{max(3, 5 * k):.0f}" fill="{YELLOW}"/>')
        for i in range(n * 2):
            leaf = col if col == t["far"] else pal(c, "green", 0.35, 0.65)
            sil.append(tree(rnd.uniform(0, w), base, size * 2160 * k * rnd.uniform(0.08, 0.16), leaf))
    plain = t["water"] if not c.night else t["near"]
    life = ox_cart((0.62 if c.portrait else 0.55) * w, hz + 0.10 * h, 150 * k, t["near"] if not c.night else t["far"],
                   YELLOW if c.night else None)
    life = f'<rect y="{hz + 0.10 * h:.0f}" width="{w}" height="{8 * k:.0f}" fill="{t["mid"]}" opacity=".6"/>' + life
    return frame(c, "bagan", "".join(back), "".join(sil), life, lights, ground=plain,
                 bare_back=glow(c, 0.22, 0.6) if c.night else "")


# ---------------------------------------------------------------- Wat Arun shapes

def prang(cx, base, h, fill, flecks=None, rnd=None, slim=1.0):
    """Wat Arun prang: terraced base, tall tiered body with small ledges, rounded corn-cob tip, trident."""
    s = slim
    half = [(0.30 * h * s, base), (0.30 * h * s, base - 0.04 * h), (0.25 * h * s, base - 0.04 * h), (0.25 * h * s, base - 0.08 * h),
            (0.21 * h * s, base - 0.08 * h), (0.21 * h * s, base - 0.12 * h)]
    y = base - 0.12 * h
    for i in range(9):                      # body: near-straight, tiered ledges
        wv = (0.15 - i * 0.006) * h * s
        half += [(wv + 0.012 * h * s, y), (wv + 0.012 * h * s, y - 0.012 * h), (wv, y - 0.012 * h), (wv, y - 0.054 * h)]
        y -= 0.054 * h
    w0 = half[-1][0]
    for t in [i / 12 for i in range(13)]:   # corn-cob tip
        half.append((w0 * math.cos(t * math.pi / 2) ** 0.75, y - 0.30 * h * t))
    y_top = y - 0.30 * h
    out = [poly(sym(cx, half), fill)]
    out.append(f'<line x1="{cx:.0f}" y1="{y_top:.0f}" x2="{cx:.0f}" y2="{base - h:.0f}" stroke="{fill}" stroke-width="{max(2, h * 0.008):.1f}"/>')
    for dx in (-1, 1):
        out.append(f'<line x1="{cx:.0f}" y1="{base - 0.985 * h:.0f}" x2="{cx + dx * 0.025 * h:.0f}" y2="{base - 1.005 * h:.0f}" '
                   f'stroke="{fill}" stroke-width="{max(2, h * 0.006):.1f}"/>')
    if flecks and rnd:                      # coloured porcelain
        for _ in range(int(140 * slim)):
            fy = rnd.uniform(base - 0.80 * h, base - 0.12 * h)
            f = (base - fy) / h
            wmax = 0.16 * h * s * (1 if f < 0.55 else max(0.05, 1 - (f - 0.55) / 0.4))
            out.append(f'<circle cx="{cx + rnd.uniform(-wmax, wmax):.0f}" cy="{fy:.0f}" r="{max(1.5, h * 0.004):.1f}" '
                       f'fill="{rnd.choice(flecks)}" opacity=".85"/>')
    return "".join(out)


def thai_hall(x0, x1, base, h, wall, roof, edge):
    """Ordination hall seen from the river: white wall, two layered roof tiers with green edges, chofa horns."""
    w = x1 - x0
    out = [f'<rect x="{x0:.0f}" y="{base - 0.40 * h:.0f}" width="{w:.0f}" height="{0.40 * h:.0f}" fill="{wall}"/>']
    for i, (inset, lift, th) in enumerate(((-0.06, 0.40, 0.28), (0.10, 0.62, 0.30))):
        a, b = x0 + inset * w, x1 - inset * w
        yb, yt = base - lift * h, base - (lift + th) * h
        out.append(poly([(a, yb), (b, yb), (b - 0.10 * w, yt), (a + 0.10 * w, yt)], roof))
        out.append(f'<rect x="{a:.0f}" y="{yb - 0.03 * h:.0f}" width="{b - a:.0f}" height="{0.03 * h:.0f}" fill="{edge}"/>')
        for ex, d in ((a + 0.10 * w, -1), (b - 0.10 * w, 1)):   # chofa: an upturned horn at each gable end
            out.append(f'<path d="M{ex:.0f},{yt:.0f} q{d * 0.02 * w:.0f},{-0.10 * h:.0f} {d * 0.05 * w:.0f},{-0.14 * h:.0f}" '
                       f'stroke="{edge}" stroke-width="{max(2, 0.03 * h):.1f}" fill="none"/>')
    return "".join(out)


def sala(cx, base, h, post, roof):
    w = 0.9 * h
    out = [f'<rect x="{cx - w / 2 + k * w * 0.3:.0f}" y="{base - 0.5 * h:.0f}" width="{max(2, 0.04 * h):.0f}" height="{0.5 * h:.0f}" fill="{post}"/>'
           for k in range(4)]
    out.append(poly([(cx - 0.7 * w, base - 0.5 * h), (cx + 0.7 * w, base - 0.5 * h), (cx + 0.3 * w, base - 0.85 * h), (cx - 0.3 * w, base - 0.85 * h)], roof))
    out.append(poly([(cx - 0.35 * w, base - 0.85 * h), (cx + 0.35 * w, base - 0.85 * h), (cx, base - 1.1 * h)], roof))
    return "".join(out)


def bangkok(g, w, h, cfg):
    c = Ctx(g, w, h, cfg, 3)
    t, k, hz, rnd = c.t, c.k, c.hz, c.rnd
    fx = 0.50 * w if c.portrait else 0.34 * w
    lights, sil = [], []
    # far city across, low and faint (right side)
    x = (0.58 if not c.portrait else 0.75) * w
    while x < w:
        tw = rnd.uniform(60, 140) * k
        sil.append(tower(c, x, tw, rnd.uniform(0.04, 0.16) * 2160 * k, t["far"], lights))
        x += tw + rnd.uniform(6, 30) * k
    if c.night:
        gold = mix(YELLOW, CHART_DARK["orange"], 0.30)
        stone, roof, edge, wall = gold, mix(CHART_DARK["orange"], t["near"], 0.25), mix(YELLOW, "#FFFFFF", 0.3), mix("#C9D1E0", t["near"], 0.55)
        flecks = None
    else:
        stone = "#C8C2B6"
        roof, edge, wall = mix(CHART_LIGHT["orange"], "#FFFFFF", 0.1), mix(CHART_LIGHT["green"], "#FFFFFF", 0.2), "#F4F1EA"
        flecks = [CHART_LIGHT["orange"], CHART_LIGHT["green"], CHART_LIGHT["cyan"], CHART_LIGHT["brick"], "#FFFFFF"]
    bank = hz - 30 * k
    ph = 0.56 * 2160 * k
    for dx, sh in ((-0.17, 0.42), (0.17, 0.42)):      # rear satellites
        sil.append(prang(fx + dx * 2160 * k, bank - 0.02 * ph, sh * ph, stone, flecks, rnd, 0.55))
    sil.append(prang(fx, bank, ph, stone, flecks, rnd))
    for dx, sh in ((-0.26, 0.48), (0.26, 0.48)):      # front satellites
        sil.append(prang(fx + dx * 2160 * k, bank, sh * ph, stone, flecks, rnd, 0.55))
    hall_h = 0.12 * 2160 * k
    sil.append(thai_hall(fx - 0.62 * 2160 * k, fx - 0.36 * 2160 * k, bank, hall_h, wall, roof, edge))
    sil.append(thai_hall(fx + 0.34 * 2160 * k, fx + 0.52 * 2160 * k, bank, hall_h * 0.85, wall, roof, edge))
    leaf = pal(c, "green", 0.25, 0.65)
    for i in range(12):
        tx = fx + rnd.choice([-1, 1]) * rnd.uniform(0.18, 0.7) * 2160 * k
        sil.append(tree(tx, bank, rnd.uniform(28, 60) * k, leaf))
    sil.append(f'<rect x="0" y="{bank:.0f}" width="{w}" height="{30 * k:.0f}" fill="{wall}"/>')   # river wall
    for sx in (fx - 0.80 * 2160 * k, fx + 0.62 * 2160 * k):
        sil.append(sala(sx, bank, 80 * k, wall, roof))
    if c.night:
        for i in range(int(w / (90 * k))):
            lx = (i + 0.5) * 90 * k
            sil.append(f'<circle cx="{lx:.0f}" cy="{bank + 10 * k:.0f}" r="{max(2, 4 * k):.0f}" fill="{YELLOW}"/>')
            if i % 2 == 0:
                lights.append((lx, bank + 10 * k))
        back = glow(c, 0.22, 0.4)
    else:
        back = sun(c, 0.80 * w, (0.42 if c.portrait else 0.26) * h)
    boats = (boat(0.58 * w, hz + 0.10 * h, 330 * k, pal(c, "brick", 0.05, 0.45), YELLOW if c.night else None)
             + boat(0.18 * w if not c.portrait else 0.15 * w, hz + 0.20 * h, 260 * k, pal(c, "navy", 0.05, 0.45), YELLOW if c.night else None))
    return frame(c, "bangkok", back, "".join(sil), boats, lights, bare_back=glow(c, 0.22, 0.4) if c.night else "")


# ---------------------------------------------------------------- Pyinmana: Shan Lake

def lake_pavilion(cx, deck, h, roof, wall, stilt, gold, lit=None):
    """Shan Lake pavilion, Pyinmana (owner-confirmed name; after Commons photos): square hall on stilts in the water, three tiers of green roof
    with upturned eaves, gold finial."""
    w = 0.9 * h
    out = []
    for k in range(6):
        x = cx - w * 0.55 + k * w * 0.22
        out.append(f'<rect x="{x:.0f}" y="{deck:.0f}" width="{max(2, 0.035 * h):.0f}" height="{0.07 * h:.0f}" fill="{stilt}"/>')
    out.append(f'<rect x="{cx - 0.62 * w:.0f}" y="{deck - 0.04 * h:.0f}" width="{1.24 * w:.0f}" height="{0.05 * h:.0f}" fill="{wall}"/>')
    out.append(f'<rect x="{cx - 0.42 * w:.0f}" y="{deck - 0.30 * h:.0f}" width="{0.84 * w:.0f}" height="{0.27 * h:.0f}" fill="{wall}"/>')
    for i in range(4):
        wx = cx - 0.36 * w + i * 0.2 * w
        out.append(f'<rect x="{wx:.0f}" y="{deck - 0.25 * h:.0f}" width="{0.11 * w:.0f}" height="{0.15 * h:.0f}" fill="{lit or stilt}"/>')
    y = deck - 0.30 * h
    for i in range(3):
        rw = w * (0.62 - i * 0.17)
        rh = 0.12 * h
        tip = rw * 0.18
        out.append(poly([(cx - rw - tip, y - rh * 0.9), (cx - rw, y), (cx + rw, y), (cx + rw + tip, y - rh * 0.9),
                         (cx + rw * 0.55, y - rh), (cx - rw * 0.55, y - rh)], roof))
        y -= rh
        out.append(f'<rect x="{cx - rw * 0.35:.0f}" y="{y - 0.05 * h:.0f}" width="{rw * 0.7:.0f}" height="{0.05 * h:.0f}" fill="{wall}"/>')
        y -= 0.05 * h
    out.append(poly([(cx - 0.03 * h, y), (cx + 0.03 * h, y), (cx, y - 0.22 * h)], gold))
    return "".join(out)


def causeway(x0, x1, deck, k, rail, lamps=None, lights=None):
    out = [f'<rect x="{x0:.0f}" y="{deck:.0f}" width="{x1 - x0:.0f}" height="{12 * k:.0f}" fill="{rail}"/>',
           f'<rect x="{x0:.0f}" y="{deck - 30 * k:.0f}" width="{x1 - x0:.0f}" height="{7 * k:.0f}" fill="{rail}"/>']
    x = x0
    while x < x1:
        out.append(f'<rect x="{x:.0f}" y="{deck - 30 * k:.0f}" width="{6 * k:.0f}" height="{30 * k:.0f}" fill="{rail}"/>')
        out.append(f'<rect x="{x:.0f}" y="{deck + 8 * k:.0f}" width="{5 * k:.0f}" height="{30 * k:.0f}" fill="{rail}" opacity=".7"/>')
        if lamps and int((x - x0) / (22 * k)) % 6 == 0:
            out.append(f'<circle cx="{x:.0f}" cy="{deck - 36 * k:.0f}" r="{max(2, 5 * k):.0f}" fill="{lamps}"/>')
            lights.append((x, deck - 36 * k))
        x += 22 * k
    return "".join(out)


def buffalo(x, ground, s, fill):
    return (f'<ellipse cx="{x:.0f}" cy="{ground - 0.55 * s:.0f}" rx="{0.42 * s:.0f}" ry="{0.24 * s:.0f}" fill="{fill}"/>'
            f'<ellipse cx="{x + 0.46 * s:.0f}" cy="{ground - 0.52 * s:.0f}" rx="{0.13 * s:.0f}" ry="{0.10 * s:.0f}" fill="{fill}"/>'
            f'<path d="M{x + 0.40 * s:.0f},{ground - 0.62 * s:.0f} q{-0.12 * s:.0f},{-0.12 * s:.0f} {-0.02 * s:.0f},{-0.16 * s:.0f}" stroke="{fill}" stroke-width="{0.04 * s:.1f}" fill="none"/>'
            + "".join(f'<rect x="{x + dx * s:.0f}" y="{ground - 0.42 * s:.0f}" width="{0.06 * s:.0f}" height="{0.42 * s:.0f}" fill="{fill}"/>'
                      for dx in (-0.32, -0.2, 0.18, 0.28)))


def pyinmana(g, w, h, cfg):
    c = Ctx(g, w, h, cfg, 8)
    t, k, hz, rnd = c.t, c.k, c.hz, c.rnd
    leaf = pal(c, "green", 0.30, 0.66)
    back = [] if c.night else [sun(c, (0.70 if c.portrait else 0.50) * w, (0.44 if c.portrait else 0.20) * h)]
    if c.night:
        back.append(moon(c, (0.70 if c.portrait else 0.50) * w, (0.40 if c.portrait else 0.20) * h, 80 * k))
    sil = []
    for i in range(int(60 * w / 3840) + 12):    # far tree line around the lake
        sil.append(tree(rnd.uniform(0, w), hz, rnd.uniform(30, 70) * k, leaf))
    lights = []
    px = 0.60 * w if c.portrait else 0.64 * w
    deck = hz + 0.045 * h
    roof = pal(c, "green", 0.10, 0.45)
    wall = "#F4F1EA" if not c.night else mix("#C9D1E0", t["near"], 0.5)
    lit = YELLOW if c.night else None
    front = [causeway(-10, px - 0.25 * 2160 * k, deck, k, wall if not c.night else mix("#C9D1E0", t["near"], 0.4),
                      YELLOW if c.night else None, lights)]
    front.append(lake_pavilion(px, deck, 0.34 * 2160 * k, roof, wall, t["near"], YELLOW, lit))
    if c.night:
        lights.append((px, deck - 0.1 * 2160 * k))
    # near bank (right) with two water buffalo
    nb = hz + (0.29 if c.portrait else 0.22) * h
    bank = pal(c, "green", 0.2, 0.62)
    bx = 0.45 if c.portrait else 0.62
    front.append(f'<path d="M{bx * w:.0f},{h:.0f} C{(bx + 0.08) * w:.0f},{nb + 0.03 * h:.0f} {(bx + 0.12) * w:.0f},{nb:.0f} {(bx + 0.18) * w:.0f},{nb:.0f} L{w},{nb:.0f} L{w},{h} Z" fill="{bank}"/>')
    front.append(buffalo(0.85 * w, nb + 0.01 * h, 190 * k, t["near"]) + buffalo(0.94 * w, nb + 0.005 * h, 165 * k, t["near"]))
    return frame(c, "pyinmana", "".join(back), "".join(sil), "".join(front), lights)



PLACES = {"bangkok": bangkok, "yangon": yangon, "mandalay": mandalay, "bagan": bagan, "pyinmana": pyinmana}
