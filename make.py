"""Make house style wallpapers.

python3 make.py            build every wallpaper (PNG + SVG), the contact sheets and wallpapers/stamp.json
python3 make.py <style>    build one style (and refresh the stamp)
python3 make.py install    copy the [follow] pair from config.toml for a light/dark theme switcher
"""
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "tools"))
import stamp  # noqa: E402

OUT = HERE / "wallpapers"   # tracked: people can download without building (as in duck-screens)
# iPhone Duo (foldable) sizes come from Apple's wallpaper files, as in duck_screens. The open screen has a
# vertical crease at the centre; the closed (outer) screen shows the right half of the open file.
SIZES = {"desktop": (3840, 2160), "mac": (2560, 1600), "iphone": (1290, 2796),
         "duo-open": (2670, 1878), "duo-closed": (1398, 2034), "duo-upright": (1878, 2670)}
PORTRAIT = {"iphone", "duo-open", "duo-closed", "duo-upright"}   # devices that take PHONE_STYLES only
PHONE_STYLES = {"quiet", "crop", "duckgrid", "pixel", "place"}

from marks import (FONTS, FONT, NAVY, WHITE, YELLOW, Ground, GROUNDS, LOCKUP, MONOGRAM, WORDMARK,  # noqa: E402
                   WORDMARK_HOLLOW, DUCK, DUCK_HOLLOW, hs_root, asset, place, ratio, ground_rect,
                   lockup_low_left, text)
from bold import BOLD  # noqa: E402
from places import PLACES  # noqa: E402


# ---------------------------------------------------------------- styles



def quiet(g, w, h, cfg):
    return ground_rect(g, w, h) + lockup_low_left(g, w, h)[0]


def place_style(g, w, h, cfg):
    fs = 0.03 * w if h > w else 0.0115 * w
    gap = 2.2 * fs
    svg, x, bottom, lw = lockup_low_left(g, w, h, extra=gap)
    text = (f'<text x="{x:.0f}" y="{bottom + gap:.0f}" {FONT} font-size="{fs:.0f}" '
            f'letter-spacing="{fs * 0.09:.1f}" fill="{g.line}">{cfg["place"]}</text>')
    return ground_rect(g, w, h) + svg + text


def crop(g, w, h, cfg):
    if h > w:
        svg, _ = place(MONOGRAM, 0.12 * w, 0.52 * h, 0.96 * w, g.tone)
    else:
        svg, _ = place(MONOGRAM, 0.46 * w, 0.30 * h, 0.62 * w, g.tone)
    return ground_rect(g, w, h) + svg


def pixel(g, w, h, cfg):
    if h > w:
        svg, _ = place(DUCK, -0.14 * w, 0.52 * h, 1.10 * w, g.tone, YELLOW)
    else:
        svg, _ = place(DUCK, 0.46 * w, 0.28 * h, 0.62 * w, g.tone, YELLOW)
    return ground_rect(g, w, h) + svg


def wordmark(g, w, h, cfg):
    ww = 0.78 * w
    wh = ww * ratio(WORDMARK_HOLLOW)
    svg, _ = place(WORDMARK_HOLLOW, (w - ww) / 2, (h - wh) / 2, ww, g.mark, mark=True)
    return ground_rect(g, w, h) + svg


def duckgrid(g, w, h, cfg):
    cell = 0.1 * max(w, h)
    dw = 0.39 * cell
    cols, rows = int(w / cell) + 2, int(h / cell) + 1
    special = (int(cols * 0.6), int(rows * 0.6))
    out = [ground_rect(g, w, h)]
    for r in range(rows):
        for c in range(cols):
            x = c * cell + (cell / 2 if r % 2 else 0) + (cell - dw) / 2 - cell / 4
            y = r * cell + (cell - dw) / 2
            if (c, r) == special:
                out.append(place(DUCK_HOLLOW, x, y, dw, g.mark, mark=True)[0])
            else:
                out.append(place(DUCK_HOLLOW, x, y, dw, g.grid, g.grid)[0])
    return "".join(out)


def construction(g, w, h, cfg):
    _, vw, vh, _ = asset(WORDMARK)
    ww = 0.5 * w
    s = ww / vw
    x0, y0 = (w - ww) / 2, (h - vh * s) / 2
    # type lines in wordmark units (Zen Maru Gothic outlines): top 0, x-height 222, baseline 713
    top, xh, base = y0, y0 + 222 * s, y0 + 713 * s
    step = 57 * s
    out = [ground_rect(g, w, h), f'<g stroke="{g.grid}" stroke-width="{w / 1920:.1f}">']
    xx = x0 % step
    while xx < w:
        out.append(f'<line x1="{xx:.1f}" y1="0" x2="{xx:.1f}" y2="{h}"/>')
        xx += step
    yy = base % step
    while yy < h:
        out.append(f'<line x1="0" y1="{yy:.1f}" x2="{w}" y2="{yy:.1f}"/>')
        yy += step
    out.append(f'</g><g stroke="{g.line}" stroke-width="{w / 1280:.1f}">')
    over = 0.08 * w
    for yv in (top, xh, base):
        out.append(f'<line x1="{x0 - over:.1f}" y1="{yv:.1f}" x2="{x0 + ww + over:.1f}" y2="{yv:.1f}"/>')
    out.append("</g>")
    fs = 0.0095 * w
    font = f'{FONT} font-size="{fs:.0f}" letter-spacing="{fs * 0.09:.1f}" fill="{g.line}"'
    for yv, label in ((top, "ASCENDER"), (xh, "X-HEIGHT"), (base, "BASELINE")):
        out.append(f'<text x="{x0 + ww + over + fs * 0.6:.1f}" y="{yv + fs * 0.35:.1f}" {font}>{label}</text>')
    out.append(place(WORDMARK, x0, y0, ww, g.mark, mark=True)[0])
    out.append(f'<text x="{x0:.1f}" y="{h - 0.065 * h:.1f}" {font}>ZEN MARU GOTHIC · OUTLINED</text>')
    return "".join(out)


STYLES = {"quiet": quiet, "crop": crop, "wordmark": wordmark, "duckgrid": duckgrid,
          "construction": construction, "pixel": pixel, "place": place_style}
STYLES.update(BOLD)
STYLES.update(PLACES)
PHONE_STYLES |= set(BOLD) | set(PLACES)


# ---------------------------------------------------------------- build

def load_config() -> dict:
    return tomllib.loads((HERE / "config.toml").read_text())


def jobs(only: str | None = None) -> list[tuple[str, str, str]]:
    out = []
    for style in STYLES:
        if only and style != only:
            continue
        for ground in GROUNDS:
            for device in SIZES:
                if device in PORTRAIT and style not in PHONE_STYLES:
                    continue
                out.append((style, ground, device))
    return out


def duo_open(style: str, g: Ground, w: int, h: int, cfg: dict) -> str:
    """Open Duo screen. The right half must work alone (it is the closed screen) and nothing sits on the
    crease: draw the portrait layout in the right half on a full-width ground. duckgrid is a soft pattern,
    so it may cross the crease; its one mark duck already falls in the right half, below the clock."""
    if style == "duckgrid":
        return duckgrid(g, w, h, cfg)
    hw = w // 2
    if style in BOLD or style in PLACES:   # full-bleed styles: the left half gets the background only
        left = STYLES[style](g, hw, h, {**cfg, "_bare": True})
        inner = STYLES[style](g, hw, h, cfg)
        return (ground_rect(g, w, h) + f'<svg data-half="left" x="0" y="0" width="{w / 2:.1f}" height="{h}">{left}</svg>'
                + f'<svg data-half="right" x="{w / 2:.1f}" y="0" width="{w / 2:.1f}" height="{h}">{inner}</svg>')
    inner = STYLES[style](g, hw, h, cfg).replace(ground_rect(g, hw, h), "", 1)
    return ground_rect(g, w, h) + f'<svg data-half="right" x="{w / 2:.1f}" y="0" width="{w / 2:.1f}" height="{h}">{inner}</svg>'


def compose(style: str, ground: str, device: str, cfg: dict) -> str:
    g = GROUNDS[ground]
    if device == "duo-closed":
        # the closed screen = the right half of the open file, scaled to fill
        ow, oh = SIZES["duo-open"]
        cw, ch = SIZES["duo-closed"]
        body = duo_open(style, g, ow, oh, cfg)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{cw}" height="{ch}" '
                f'viewBox="{ow / 2:.0f} 0 {ow / 2:.0f} {oh}" preserveAspectRatio="xMidYMid slice">{body}</svg>')
    w, h = SIZES[device]
    body = duo_open(style, g, w, h, cfg) if device == "duo-open" else STYLES[style](g, w, h, cfg)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'


def out_path(style: str, ground: str, device: str, kind: str = "png") -> Path:
    """wallpapers/<device>/<png|svg>/<style>-<ground>.<ext>; the Duo screens share one folder."""
    if device.startswith("duo-"):
        return OUT / "duo" / kind / f"{style}-{ground}-{device[4:]}.{kind}"
    return OUT / device / kind / f"{style}-{ground}.{kind}"


def svg_path(style: str, ground: str, device: str) -> Path:
    return out_path(style, ground, device, "svg")


def resvg(src: Path, dst: Path, *extra: str) -> None:
    subprocess.run(["resvg", "--use-fonts-dir", str(FONTS), *extra, str(src), str(dst)], check=True)


def render(job: tuple[str, str, str], cfg: dict, tmp: Path) -> Path:
    style, ground, device = job
    src = svg_path(style, ground, device)      # the SVG twin is kept next to the PNG
    dst = out_path(style, ground, device)
    src.parent.mkdir(parents=True, exist_ok=True)
    dst.parent.mkdir(parents=True, exist_ok=True)
    src.write_text(compose(style, ground, device, cfg))
    resvg(src, dst)
    return dst


SHEETS = {"desktop": ["desktop"], "mac": ["mac"], "iphone": ["iphone"],
          "duo": ["duo-open", "duo-closed", "duo-upright"]}


def sheet(name: str, tmp: Path) -> Path:
    """Contact sheet: one row per style and ground, one column per screen (duo) or per ground.
    The duo sheet marks the crease with a red dashed line; the wallpapers have no line."""
    devices = SHEETS[name]
    th = 360 if name == "duo" else None
    pad, lab = 32, 48
    styles = [s for s in STYLES if devices[0] not in PORTRAIT or s in PHONE_STYLES]
    if name == "duo":
        rows = [(s, g) for s in styles for g in GROUNDS]
        cells = [[(s, g, d) for d in devices] for s, g in rows]
        size = {d: (round(th * SIZES[d][0] / SIZES[d][1]), th) for d in devices}
    else:
        d = devices[0]
        w, h = SIZES[d]
        tw = 640 if w > h else 300
        size = {d: (tw, round(tw * h / w))}
        cells = [[(s, g, d) for g in GROUNDS] for s in styles]
    rowh = max(v[1] for v in size.values()) + lab + pad
    sw = max(sum(size[c[2]][0] + pad for c in row) for row in cells) + pad
    sh = len(cells) * rowh + pad
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
             f'width="{sw}" height="{sh}"><rect width="100%" height="100%" fill="#8A8F99"/>']
    for r, row in enumerate(cells):
        x, y = pad, pad + r * rowh
        for style, ground, device in row:
            tw, tth = size[device]
            label = f"{style}-{ground}" + (f" {device[4:]}" if name == "duo" else "")
            parts.append(f'<text x="{x}" y="{y + 32}" {FONT} font-size="26" font-weight="700" fill="#FFF">{label}</text>')
            rel = out_path(style, ground, device).relative_to(OUT).as_posix()
            parts.append(f'<image x="{x}" y="{y + lab}" width="{tw}" height="{tth}" xlink:href="{rel}"/>')
            dash = 'stroke="#E0312B" stroke-width="2" stroke-dasharray="8 6"'
            if device == "duo-open":
                parts.append(f'<line x1="{x + tw / 2}" y1="{y + lab}" x2="{x + tw / 2}" y2="{y + lab + tth}" {dash}/>')
            elif device == "duo-upright":
                parts.append(f'<line x1="{x}" y1="{y + lab + tth / 2}" x2="{x + tw}" y2="{y + lab + tth / 2}" {dash}/>')
            x += tw + pad
    parts.append("</svg>")
    src = tmp / f"sheet-{name}.svg"
    src.write_text("".join(parts))
    dst = OUT / f"sheet-{name}.png"
    resvg(src, dst, "--resources-dir", str(OUT))
    return dst


def write_stamp(out: Path = OUT) -> dict:
    return stamp.make(out, out / "stamp.json", "house-wallpapers",
                      {"house-style": hs_root() / "stamp.json"})


def build(only: str | None = None) -> list[Path]:
    cfg = load_config()
    todo = jobs(only)
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        with ThreadPoolExecutor(max_workers=4) as pool:
            done = list(pool.map(lambda j: render(j, cfg, tmp), todo))
        for name in SHEETS:
            sheet(name, tmp)
    s = write_stamp()
    print(f"{len(done)} wallpapers, stamp {s['hash']}")
    return done


def install() -> None:
    cfg = load_config()["follow"]
    dest = Path(cfg["dest"]).expanduser()
    dest.mkdir(parents=True, exist_ok=True)
    for mode in ("light", "dark"):
        src = OUT / "desktop" / "png" / f"{cfg[mode]}.png"
        if not src.is_file():
            raise SystemExit(f"{src} missing: run make.py first")
        shutil.copyfile(src, dest / f"house-{mode}.png")
        print(f"{mode}: {cfg[mode]} -> {dest / f'house-{mode}.png'}")


def main(argv: list[str]) -> int:
    if argv and argv[0] == "install":
        install()
    elif argv and argv[0] not in STYLES:
        print(__doc__)
        return 2
    else:
        build(argv[0] if argv else None)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
