"""Visibility triage tests. No generated footage or external packages required."""
from fractions import Fraction
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_visibility as lens


class Visibility(unittest.TestCase):
    clear = (0.24, 40)
    flat = (0.0, 0.0)

    def test_caption_and_title_do_not_hide_blocked_lens(self):
        w = lens.WIDTH
        plane = bytearray([80]) * (w * lens.HEIGHT)
        plane[:8*w] = bytes([0, 255]) * (4*w)
        plane[50*w:] = bytes([0, 255]) * (7*w)
        self.assertEqual(lens.detail(plane), self.flat)
        with self.assertRaises(ValueError):
            lens.detail(plane[:-1])

    def test_row_wrap_and_smooth_gradients(self):
        # No false horizontal edge from the end of one row to the next.
        plane = bytes(x * 5 for x in range(lens.WIDTH)) * lens.HEIGHT
        edges, sigma = lens.detail(plane)
        self.assertEqual(edges, 0)
        self.assertGreater(sigma, lens.MAX_SIGMA)
        self.assertEqual(lens.check([(edges, sigma)], 24)["review"][0]["reasons"],
                         ["low_detail"])

    def test_detail_and_low_contrast(self):
        plane = bytes([0, 255]) * (lens.WIDTH * lens.HEIGHT // 2)
        self.assertEqual(lens.check([lens.detail(plane)], 24)["review"], [])
        self.assertEqual(lens.check([(0.2, 10)], 24)["review"][0]["reasons"],
                         ["low_contrast"])

    def test_shot_boundaries_and_handles(self):
        metrics = [self.flat] * 2 + [self.clear] * 20 + [self.flat] * 3
        rows = [dict(frame48=120+2*i, stats=dict(shotId="a" if i < 23 else "b"))
                for i in range(len(metrics))]
        result = lens.check(metrics, Fraction(24), rows)
        self.assertEqual(result["flagged_frames"], 5)
        a, b, c = result["review"]
        self.assertEqual(a["frame48"], [120, 122])
        self.assertEqual(a["pictures"], [0, 1])
        self.assertEqual(a["seconds"], [0.0, 0.083333])
        self.assertEqual(a["inspect_seconds"], [0.0, 0.583333])
        self.assertIn("possible_obstruction", a["reasons"])
        self.assertEqual(b["pictures"], [22, 22])
        self.assertEqual(c["pictures"], [23, 24])
        self.assertEqual(b["inspect_seconds"][1], c["inspect_seconds"][0])
        self.assertNotIn("possible_obstruction", c["reasons"])

    def test_no_sidecar(self):
        result = lens.check([self.clear, self.flat, self.clear], 48)
        self.assertEqual(result["review"][0]["pictures"], [1, 1])
        self.assertNotIn("frame48", result["review"][0])
        self.assertNotIn("possible_obstruction", result["review"][0]["reasons"])

    def test_reject_inconsistent_timing(self):
        with self.assertRaises(ValueError):
            lens.check([], 24)
        with self.assertRaises(ValueError):
            lens.check([self.clear], 0)
        with self.assertRaises(ValueError):
            lens.check([self.clear], 24, [])
        with self.assertRaises(ValueError):
            lens.check([self.clear] * 2, 48, [dict(frame48=0), dict(frame48=2)])


if __name__ == "__main__":
    unittest.main()
