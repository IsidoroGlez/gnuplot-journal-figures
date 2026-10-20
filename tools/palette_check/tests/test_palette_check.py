"""Tests for palette_check.py. Run from the repository root with
    python3 -m unittest discover -s tools/palette_check/tests -v
(only the standard library, numpy and, for the PNG test, matplotlib are needed)."""
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

import palette_check as pc  # noqa: E402

COLORS = [c for _, c in pc.DEFAULT_PALETTE]
NAMES = [n for n, _ in pc.DEFAULT_PALETTE]


def run_main(argv):
    """palette_check.main() with its report swallowed."""
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return pc.main(argv)


class ColourDifference(unittest.TestCase):
    def test_cie76_black_white(self):
        d = pc.delta_e76(pc.rgb_to_lab((0, 0, 0)), pc.rgb_to_lab((255, 255, 255)))
        self.assertAlmostEqual(d, 100.0, delta=0.05)

    def test_ciede2000_against_sharma_reference_pairs(self):
        # Sharma, Wu, Dalal (2005), supplementary test data: (Lab1, Lab2, expected)
        pairs = [
            ((50.0, 2.6772, -79.7751), (50.0, 0.0, -82.7485), 2.0425),
            ((50.0, 3.1571, -77.2803), (50.0, 0.0, -82.7485), 2.8615),
            ((50.0, 2.8361, -74.0200), (50.0, 0.0, -82.7485), 3.4412),
            ((50.0, -1.3802, -84.2814), (50.0, 0.0, -82.7485), 1.0000),
            ((50.0, 2.5, 0.0), (50.0, 0.0, -2.5), 4.3065),
            ((50.0, 2.5, 0.0), (73.0, 25.0, -18.0), 27.1492),
            ((50.0, 2.5, 0.0), (61.0, -5.0, 29.0), 22.8977),
            ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
        ]
        for lab1, lab2, expected in pairs:
            with self.subTest(lab1=lab1, lab2=lab2):
                self.assertAlmostEqual(pc.delta_e2000(lab1, lab2), expected, places=3)
                self.assertAlmostEqual(pc.delta_e2000(lab2, lab1), expected, places=3)


class Variants(unittest.TestCase):
    def test_normal_is_unchanged(self):
        self.assertEqual(pc.variant(COLORS, "normal"), COLORS)

    def test_gray_has_equal_channels(self):
        for r, g, b in pc.variant(COLORS, "gray"):
            self.assertTrue(r == g == b)

    def test_dichromats_keep_black_and_white(self):
        for kind in ("protan", "deutan", "tritan"):
            self.assertEqual(pc.simulate_dichromat((0, 0, 0), kind), (0, 0, 0))
            for ch in pc.simulate_dichromat((255, 255, 255), kind):
                self.assertGreaterEqual(ch, 253)

    def test_hex_round_trip(self):
        for c in COLORS:
            self.assertEqual(pc.parse_hex(pc.to_hex(c)), c)
        with self.assertRaises(ValueError):
            pc.parse_hex("#12345")


class DefaultPalette(unittest.TestCase):
    def test_colours_are_distinguishable_for_all_but_grayscale(self):
        """Regression guard: editing the palette must not bring two colours closer than 10 (CIE76)."""
        report = pc.analyze(COLORS, "76", 10.0)
        for name in ("normal", "protan", "deutan", "tritan"):
            with self.subTest(variant=name):
                self.assertEqual(report[name]["pairs_below"], [])
                self.assertGreaterEqual(report[name]["min_de"], 10.0)

    def test_cli_check_passes_for_default_and_fails_for_close_colours(self):
        self.assertEqual(self._run(["--check"]), 0)
        self.assertEqual(self._run(["--check", "--colors", "#000000,#010101,#FFFFFF"]), 1)
        # grayscale is only checked on request
        self.assertEqual(self._run(["--check-gray", "--check"]), 1)

    def _run(self, argv):
        return run_main(argv)


class GnuplotFile(unittest.TestCase):
    path = os.path.join(REPO, "core", "palette.gpt")

    def test_core_palette_is_generated_from_the_default_palette(self):
        """core/palette.gpt must be exactly what this program writes (regenerate with make palette)."""
        with open(self.path) as f:
            self.assertEqual(f.read(), pc.gpt_text(NAMES, COLORS))

    def test_values_per_variant(self):
        text = pc.gpt_text(NAMES, COLORS)
        blocks = re.split(r"if \(PALETTE == (\d) \)", text)[1:]
        found = {int(blocks[i]): re.findall(r'colorSet\("c(\d)", 0x([0-9A-F]{6})\)', blocks[i + 1])
                 for i in range(0, len(blocks), 2)}
        self.assertEqual(sorted(found), [0, 1, 2, 3, 4])
        for k, name in enumerate(pc.VARIANTS):
            expected = [pc.to_hex(c)[1:] for c in pc.variant(COLORS, name)] + ["FFFFFF"]
            self.assertEqual([h for _, h in found[k]], expected)
            self.assertEqual([int(i) for i, _ in found[k]], list(range(1, 10)))


class Outputs(unittest.TestCase):
    def test_json_report_and_gpt_file(self):
        with tempfile.TemporaryDirectory() as d:
            js, gpt = os.path.join(d, "r.json"), os.path.join(d, "p.gpt")
            self.assertEqual(run_main(["--colors", "#000000,#E69F00", "--json", js, "--gpt", gpt]), 0)
            with open(js) as f:
                data = json.load(f)
            self.assertEqual(list(data["variants"]), pc.VARIANTS)
            self.assertEqual(len(data["variants"]["normal"]["matrix"]), 2)
            with open(gpt) as f:
                self.assertIn('eval colorSet("c3", 0xFFFFFF)', f.read())  # white follows the 2 colours

    def test_png_files(self):
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib not installed")
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run_main(["--png", d]), 0)
            self.assertEqual(sorted(os.listdir(d)), sorted(v + ".png" for v in pc.VARIANTS))
            for v in pc.VARIANTS:
                self.assertGreater(os.path.getsize(os.path.join(d, v + ".png")), 1000)


if __name__ == "__main__":
    unittest.main()
