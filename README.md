<p align="center">
  <img src="media/lockup.svg" width="360" alt="The htun teza lockup: the logo duck and the wordmark">
</p>

<h1 align="center">house-wallpapers</h1>

<p align="center">Desktop and phone wallpapers made from the house style marks of Htun Teza.</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/render-resvg%200.50-00205b" alt="Rendered with resvg 0.50">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-00205b" alt="Code licence: MIT"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/wallpapers-all%20rights%20reserved-ba0c2f" alt="Wallpapers: all rights reserved"></a>
  <a href="https://github.com/finerbrighterlighter/house-wallpapers/commits"><img src="https://img.shields.io/github/last-commit/finerbrighterlighter/house-wallpapers" alt="Last commit"></a>
  <img src="https://img.shields.io/github/repo-size/finerbrighterlighter/house-wallpapers" alt="Repository size">
</p>

Wallpapers made from the [house-style](https://github.com/finerbrighterlighter/house-style) marks: the wordmark, the ht monogram and the logo duck.
One generator makes 18 styles in navy, white and dark, for desktop, Mac, iPhone and iPhone Duo.
The sister repo [duck-screens](https://github.com/finerbrighterlighter/duck-screens) does the same for the duck mascot.

![Four place scenes: Trondheim by day, Yangon at night, Bagan at sunrise, Bangkok at night](media/hero.jpg)

## Download

Open a folder, tap a wallpaper, then use the download button. No build needed.

| Screen | Size | Folder |
|---|---|---|
| Desktop | 3840 × 2160 | [wallpapers/desktop/png](wallpapers/desktop/png) |
| Mac | 2560 × 1600 | [wallpapers/mac/png](wallpapers/mac/png) |
| iPhone | 1290 × 2796 | [wallpapers/iphone/png](wallpapers/iphone/png) |
| iPhone Duo | open, closed, upright | [wallpapers/duo/png](wallpapers/duo/png) |

Every PNG has an SVG twin in the `svg/` folder next to it. The contact sheets (`wallpapers/sheet-*.png`) show each set at a glance.
The wallpapers are for personal use on your own screens. See [Licence](#licence).

## Quick start

Clone house-style next to this repo. The build finds it as `../house-style` (or `../house_style`), or through `$HOUSE_STYLE`.

```
git clone https://github.com/finerbrighterlighter/house-style
git clone https://github.com/finerbrighterlighter/house-wallpapers
cd house-wallpapers
python3 make.py              # every wallpaper, PNG + SVG, and the contact sheets (about 35 s)
python3 make.py fjord        # one style only
python3 -m unittest          # tests
```

| Tool | Version | Note |
|---|---|---|
| Python | 3.11 or newer | Standard library only (`tomllib`) |
| [resvg](https://github.com/linebender/resvg) | 0.50.0 tested | Renders SVG to PNG. Other versions can give different pixels. |
| Pillow | any recent | Only for `tools/make_media.py` (the README images) |

The font, Atkinson Hyperlegible Next, is in `fonts/`, so you do not need to install it.

## How it works

1. `make.py` reads the mark SVGs from house-style. It never changes them.
2. Each style places the marks and draws its scene as plain SVG text. The SVG goes to `wallpapers/<screen>/svg/`.
3. `resvg` renders each SVG to a PNG in `wallpapers/<screen>/png/`.
4. `wallpapers/stamp.json` records a hash of every file and the house-style stamp hash.
5. `python3 tools/stamp.py check wallpapers/stamp.json` exits 1 when house-style changed after the build.

The build has no random input: every random pattern uses a fixed seed.
With the same house-style version and the same resvg version, two builds give the same files.

Captions and the place line are in `config.toml`.

## Outputs

```
wallpapers/
├── desktop/   png/ + svg/   3840 × 2160
├── mac/       png/ + svg/   2560 × 1600
├── iphone/    png/ + svg/   1290 × 2796
├── duo/       png/ + svg/   iPhone Duo: <style>-<ground>-{open,closed,upright}
├── sheet-{desktop,mac,iphone,duo}.png
└── stamp.json
```

On the iPhone Duo, the closed screen is the right half of the open screen, scaled to fill. Nothing important sits on the fold.

## Styles

Each style comes in three grounds: navy, white and dark.

| Group | Style | Look | Phone and Duo |
|---|---|---|---|
| Quiet | quiet | Plain ground, small lockup at the lower left | Yes |
| | crop | Large tone-on-tone "ht", cut by the edges | Yes |
| | wordmark | Large outline wordmark, centred | No |
| | duckgrid | Faint outline ducks; one duck in the mark colour | Yes |
| | construction | Wordmark on a grid with type lines | No |
| | pixel | Large tone-on-tone logo duck with a yellow beak | Yes |
| | place | Lockup with the city name | Yes |
| Bold | split | Ground and yellow fields; a giant wordmark changes colour at the edge | Yes |
| | letterpress | Wordmark pressed into paper, with a blind duck | Yes |
| | emboss | The duck raised from a card | Yes |
| | city | A block duck in an isometric block terrain | Yes |
| | blueprint | Drawing sheet of the duck with dimensions | Yes |
| Places | fjord | Trondheim: the river warehouses (Bryggene) under the fjord hills | Yes |
| | bangkok | Wat Arun from the Chao Phraya; floodlit gold at night | Yes |
| | yangon | Shwedagon on its hill above Kandawgyi Lake | Yes |
| | mandalay | Palace wall, gate pavilions and the moat, Mandalay Hill behind | Yes |
| | bagan | Red-brick stupas and temples; balloons by day, floodlit temples at night | Yes |
| | pyinmana | Shan Lake: a green tiered pavilion on the water, a white-railed walkway | Yes |

The place scenes follow one rule: by day the buildings read first, at night the lights read first.

![Desktop contact sheet](media/wallpapers-desktop.jpg)

<details>
<summary>iPhone and iPhone Duo contact sheets</summary>

![iPhone contact sheet](media/wallpapers-phone.jpg)
![iPhone Duo contact sheet](media/wallpapers-iphone-duo.jpg)

</details>

## Layout

```
house-wallpapers/
├── make.py         build, sizes, the quiet styles, contact sheets, stamp
├── bold.py         the bold styles and the Trondheim fjord
├── places.py       the place scenes
├── marks.py        house-style lookup, grounds, mark placement
├── config.toml     captions, place line, light/dark pair
├── fonts/          Atkinson Hyperlegible Next (SIL OFL 1.1)
├── tests/          unittest
├── tools/          stamp.py (stamp/1), make_media.py (README images)
├── wallpapers/     the built wallpapers
└── media/          README images
```

## Credits

| Item | Use |
|---|---|
| [house-style](https://github.com/finerbrighterlighter/house-style) by Htun Teza | The wordmark, the monogram, the logo duck, the lockup, the palette |
| [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next), SIL OFL 1.1 | Captions |
| Public photos on [Wikimedia Commons](https://commons.wikimedia.org/) | Reference for the building shapes. The shapes are simple drawings; the repo holds no photos. |

## Licence

| Part | Licence |
|---|---|
| Code: `*.py`, `tests/`, `tools/` | MIT, see `LICENSE` |
| README and docs | CC BY 4.0 |
| Font: `fonts/` | SIL OFL 1.1, see `fonts/OFL-Atkinson.txt` |
| Wallpapers (`wallpapers/`) and `media/` | All rights reserved. They contain the house-style marks. |

You may use the wallpapers on your own screens. Do not redistribute, sell or change them, and do not use the marks elsewhere.
