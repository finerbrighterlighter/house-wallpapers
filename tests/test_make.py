import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make  # noqa: E402
from bold import BOLD  # noqa: E402
from places import PLACES  # noqa: E402

CFG = make.load_config()


def root_size(svg):
    m = re.search(r'<svg[^>]*width="(\d+)"[^>]*height="(\d+)"', svg)
    return int(m.group(1)), int(m.group(2))


def mark_box(svg):
    m = re.search(r'<svg data-mark="1" x="([\d.-]+)" y="([\d.-]+)" width="([\d.]+)" height="([\d.]+)"', svg)
    return tuple(float(v) for v in m.groups())


class TestMake(unittest.TestCase):
    def test_job_count(self):
        self.assertEqual(len(make.jobs()), 18 * 3 * 2 + 16 * 3 + 16 * 3 * 3)

    def test_duo_open_right_half(self):
        """Open screen: every style except duckgrid draws only in the right half (the closed screen)."""
        w, h = make.SIZES["duo-open"]
        for style in make.PHONE_STYLES - {"duckgrid"}:
            svg = make.compose(style, "navy", "duo-open", CFG)
            with self.subTest(style=style):
                self.assertIn(f'<svg data-half="right" x="{w / 2:.1f}" y="0" width="{w / 2:.1f}" height="{h}">', svg)

    def test_duo_duckgrid_special_right_low(self):
        w, h = make.SIZES["duo-open"]
        x, y, mw, mh = mark_box(make.compose("duckgrid", "navy", "duo-open", CFG))
        self.assertGreater(x, w / 2)
        self.assertGreater(y, 0.30 * h)

    def test_duo_closed_is_right_half(self):
        w, h = make.SIZES["duo-open"]
        svg = make.compose("crop", "navy", "duo-closed", CFG)
        self.assertIn(f'viewBox="{w / 2:.0f} 0 {w / 2:.0f} {h}"', svg)
        self.assertIn('preserveAspectRatio="xMidYMid slice"', svg)

    def test_duo_upright_below_crease(self):
        w, h = make.SIZES["duo-upright"]
        for style in ("quiet", "place"):
            x, y, mw, mh = mark_box(make.compose(style, "navy", "duo-upright", CFG))
            with self.subTest(style=style):
                self.assertGreater(y, h / 2)
                self.assertLessEqual(y + mh, 0.90 * h)

    def test_svg_size(self):
        for style, ground, device in make.jobs():
            with self.subTest(job=(style, ground, device)):
                self.assertEqual(root_size(make.compose(style, ground, device, CFG)), make.SIZES[device])

    def test_out_path(self):
        self.assertEqual(make.OUT.name, "wallpapers")
        self.assertEqual(make.out_path("crop", "navy", "duo-open"), make.OUT / "duo" / "png" / "crop-navy-open.png")
        self.assertEqual(make.out_path("crop", "navy", "mac"), make.OUT / "mac" / "png" / "crop-navy.png")
        self.assertEqual(make.svg_path("crop", "navy", "mac"), make.OUT / "mac" / "svg" / "crop-navy.svg")

    def test_no_navy_mark_on_dark(self):
        for style, ground, device in make.jobs():
            # split puts a navy wordmark on its yellow field (allowed pair), so it is exempt
            if ground == "white" or style == "split":
                continue
            svg = make.compose(style, ground, device, CFG)
            with self.subTest(job=(style, ground, device)):
                if ground == "dark":
                    self.assertEqual(svg.count("#00205B"), 0)
                elif style not in BOLD and style not in PLACES:   # bold and place styles reuse the navy ground
                    self.assertEqual(svg.count("#00205B"), 1)

    def test_missing_asset(self):
        old = os.environ.get("HOUSE_STYLE")
        os.environ["HOUSE_STYLE"] = "/nonexistent/house_style"
        try:
            with self.assertRaises(SystemExit) as cm:
                make.compose("quiet", "navy", "desktop", CFG)
            self.assertIn("/nonexistent/house_style", str(cm.exception))
        finally:
            if old is None:
                del os.environ["HOUSE_STYLE"]
            else:
                os.environ["HOUSE_STYLE"] = old

    def test_house_style_sibling(self):
        """Without $HOUSE_STYLE, a sibling house-style (or house_style) checkout is used."""
        import marks
        old = os.environ.pop("HOUSE_STYLE", None)
        try:
            with tempfile.TemporaryDirectory() as d:
                repo = Path(d) / "house-wallpapers"
                repo.mkdir()
                (Path(d) / "house-style" / "assets").mkdir(parents=True)
                self.assertEqual(marks.find_house_style(repo), Path(d) / "house-style")
            with tempfile.TemporaryDirectory() as d:
                repo = Path(d) / "house-wallpapers"
                repo.mkdir()
                with self.assertRaises(SystemExit) as cm:
                    marks.find_house_style(repo)
                self.assertIn("HOUSE_STYLE", str(cm.exception))
        finally:
            if old is not None:
                os.environ["HOUSE_STYLE"] = old

    def test_font_in_repo(self):
        import marks
        self.assertTrue((marks.FONTS / "AtkinsonHyperlegibleNext[wght].ttf").is_file())
        self.assertTrue((marks.FONTS / "OFL-Atkinson.txt").is_file())
        self.assertEqual(marks.FONTS.parent, Path(make.__file__).resolve().parent)

    def test_phone_clear_top(self):
        w, h = make.SIZES["iphone"]
        for style in ("quiet", "place", "letterpress", "emboss", "fjord", *PLACES):
            for ground in make.GROUNDS:
                x, y, mw, mh = mark_box(make.compose(style, ground, "iphone", CFG))
                with self.subTest(style=style, ground=ground):
                    self.assertGreaterEqual(y, 0.35 * h)
                    self.assertLessEqual(y + mh, 0.90 * h)
                    self.assertGreaterEqual(x, 0)
                    self.assertLessEqual(x + mw, w)

    def test_place_text(self):
        svg = make.compose("place", "navy", "desktop", {**CFG, "place": "TEST PLACE"})
        self.assertIn("TEST PLACE", svg)

    def test_places(self):
        self.assertEqual(set(PLACES), {"bangkok", "yangon", "mandalay", "bagan", "pyinmana"})
        with_cap = {**CFG, "scenes": {"yangon": {"night": "TEST NIGHT", "day": "TEST DAY"}}}
        self.assertIn("TEST NIGHT", make.compose("yangon", "navy", "desktop", with_cap))
        self.assertIn("TEST DAY", make.compose("yangon", "white", "desktop", with_cap))
        for name in PLACES:
            for ground in make.GROUNDS:
                with self.subTest(place=name, ground=ground):
                    svg = make.compose(name, ground, "desktop", CFG)
                    self.assertIn(f">{name.upper()}</text>", svg)   # caption = the city name only
                    self.assertIn("data-mark", svg)            # the lockup is there
                    bare = PLACES[name](make.GROUNDS[ground], 1335, 1878, {**CFG, "_bare": True})
                    self.assertNotIn("data-mark", bare)
                    self.assertNotIn('mask="url(#moon)"', bare)   # no second moon on the Duo left half

    def test_stamp_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            (out / "desktop").mkdir()
            (out / "desktop" / "a.png").write_bytes(b"x")
            make.write_stamp(out)
            stamp = json.loads((out / "stamp.json").read_text())
            self.assertIn("house-style", stamp["inputs"])
            self.assertEqual(stamp["source"], "house-wallpapers")


if __name__ == "__main__":
    unittest.main()
