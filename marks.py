"""Shared helpers: house style assets, grounds and placement. Used by make.py and bold.py."""
import os
import re
from collections import namedtuple
from pathlib import Path

REPO = Path(__file__).resolve().parent
FONTS = REPO / "fonts"   # Atkinson Hyperlegible Next, SIL OFL 1.1 (fonts/OFL-Atkinson.txt)
FONT = 'font-family="Atkinson Hyperlegible Next"'
NAVY, WHITE, YELLOW = "#00205B", "#FFFFFF", "#FFDC00"

# ground, mark, tone (large fills), grid (thin pattern lines), line (fine lines and labels)
Ground = namedtuple("Ground", "bg mark tone grid line")
GROUNDS = {
    "navy": Ground(NAVY, WHITE, "#0A2C6B", "#123778", "#4A6AA6"),
    "white": Ground(WHITE, NAVY, "#EDF0F5", "#DDE3EE", "#8E9AB3"),
    "dark": Ground("#0B0E14", WHITE, "#161B26", "#1C2230", "#3A4256"),
}

LOCKUP = "lockup/svg/lockup-single-navy.svg"
MONOGRAM = "wordmark/svg/monogram-navy.svg"
WORDMARK = "wordmark/svg/single-navy.svg"
WORDMARK_HOLLOW = "wordmark/svg/single-hollow-thin-navy.svg"
DUCK = "logo/svg/duck-navy.svg"
DUCK_HOLLOW = "logo/svg/duck-hollow-thin-navy.svg"


def find_house_style(repo: Path = REPO) -> Path:
    """The house style checkout: $HOUSE_STYLE, else a sibling folder named house-style or house_style."""
    if os.environ.get("HOUSE_STYLE"):
        return Path(os.environ["HOUSE_STYLE"]).expanduser()
    for name in ("house-style", "house_style"):
        p = repo.parent / name
        if (p / "assets").is_dir():
            return p
    raise SystemExit("house style not found: clone https://github.com/finerbrighterlighter/house-style "
                     f"next to this repo ({repo.parent}/house-style) or set HOUSE_STYLE")


def hs_root() -> Path:
    return find_house_style()


def asset(rel: str) -> tuple[str, float, float, str]:
    """Return (viewBox, width, height, inner markup) of a house_style asset."""
    p = hs_root() / "assets" / rel
    if not p.is_file():
        raise SystemExit(f"missing asset: {p}")
    s = p.read_text()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    vw, vh = map(float, vb.split()[2:])
    body = re.sub(r"^.*?<svg[^>]*>", "", s, count=1, flags=re.S).rsplit("</svg>", 1)[0]
    return vb, vw, vh, body


def place(rel: str, x: float, y: float, w: float, colour: str, beak: str | None = None,
          mark: bool = False) -> tuple[str, float]:
    """Place an asset at (x, y) with width w; navy becomes colour, yellow becomes beak (if set)."""
    vb, vw, vh, body = asset(rel)
    h = w * vh / vw
    body = body.replace(NAVY, colour)
    if beak:
        body = body.replace(YELLOW, beak)
    tag = ' data-mark="1"' if mark else ""
    return f'<svg{tag} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" viewBox="{vb}">{body}</svg>', h


def ratio(rel: str) -> float:
    _, vw, vh, _ = asset(rel)
    return vh / vw


def ground_rect(g: Ground, w: int, h: int) -> str:
    return f'<rect width="{w}" height="{h}" fill="{g.bg}"/>'



def lockup_low_left(g: Ground, w: int, h: int, extra: float = 0.0) -> tuple[str, float, float, float]:
    """Lockup at the lower left. Returns (svg, x, bottom of lockup, lockup width)."""
    if h > w:   # phone: clear of the dock
        lw, m, bottom = 0.42 * w, 0.08 * w, 0.86 * h - extra
    else:
        lw, m = 0.16 * w, 0.07 * h
        bottom = h - m - extra
    lh = lw * ratio(LOCKUP)
    svg, _ = place(LOCKUP, m, bottom - lh, lw, g.mark, mark=True)
    return svg, m, bottom, lw


def text(x: float, y: float, s: str, size: float, fill: str, weight: int = 400, anchor: str = "start",
         spacing: float = 0.02) -> str:
    """One line of Atkinson Hyperlegible Next text."""
    return (f'<text x="{x:.0f}" y="{y:.0f}" {FONT} font-size="{size:.0f}" font-weight="{weight}" '
            f'letter-spacing="{size * spacing:.1f}" text-anchor="{anchor}" fill="{fill}">{s}</text>')
