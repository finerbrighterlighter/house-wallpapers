"""Build the small README images in media/ (same idea as duck-screens tools/make_media.py).

Run after: python3 make.py
Usage:     python3 tools/make_media.py      (needs Pillow; the wallpaper build itself does not)

media/lockup.svg is copied from the house-style checkout, so the README header follows the marks.
"""
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from marks import hs_root  # noqa: E402

OUT = ROOT / "media"
WALL = ROOT / "wallpapers"


def save(img: Image.Image, name: str, width: int) -> None:
    img = img.convert("RGB")
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    img.save(OUT / name, "JPEG", quality=80, optimize=True, progressive=True)
    print(name, img.size, (OUT / name).stat().st_size // 1024, "KB")


def main() -> None:
    OUT.mkdir(exist_ok=True)
    save(Image.open(WALL / "sheet-desktop.png"), "wallpapers-desktop.jpg", 1400)
    save(Image.open(WALL / "sheet-iphone.png"), "wallpapers-phone.jpg", 1200)
    save(Image.open(WALL / "sheet-duo.png"), "wallpapers-iphone-duo.jpg", 820)
    # hero: four place scenes in a 2 x 2 grid
    picks = ["fjord-white", "yangon-navy", "bagan-white", "bangkok-navy"]
    tiles = [Image.open(WALL / "desktop" / "png" / f"{p}.png").convert("RGB").resize((800, 450), Image.LANCZOS) for p in picks]
    hero = Image.new("RGB", (2 * 800 + 12, 2 * 450 + 12), "#8A8F99")
    for i, t in enumerate(tiles):
        hero.paste(t, ((i % 2) * 812, (i // 2) * 462))
    save(hero, "hero.jpg", 1400)
    shutil.copyfile(hs_root() / "assets" / "lockup" / "svg" / "lockup-single-navy.svg", OUT / "lockup.svg")
    print("lockup.svg copied")


if __name__ == "__main__":
    main()
