"""Run: python -m unittest -v"""
import unittest
from preflight import font, inspect, preflight

W, H, SAFE = 1200, 800, 1160
CASES = [
    ("original", "SAVE 20%", 88, (80,386), 0, 88),
    ("short edit", "SAVE 35%", 88, (80,386), 0, 88),
    ("medium", "SAVE 35% ON ALL ITEMS", 88, (80,386), 140, 77),
    ("long", "SAVE 35% ON ALL WINTER COLLECTION ITEMS TODAY", 94, (80,386), 1753, None),
    ("left edge", "PRICE", 48, (-10,200), 10, None),
    ("bottom edge", "gjpq", 88, (80,795), 14, None),
    ("accented", "Café", 48, (80,450), 0, 48),
    ("exact right", "A", 48, (SAFE-font(48).getbbox("A",anchor="ls")[2],300), 0, 48),
]

def make_test(case):
    def test(self):
        _, text, size, baseline, overflow, fit_px = case
        result = preflight(text, size, baseline, (W,H), SAFE)
        self.assertEqual(result["overflow_px"], overflow)
        self.assertEqual(result["status"], "BLOCK" if overflow else "PASS")
        self.assertEqual(result["fit_px"], fit_px)
        if fit_px is not None:
            self.assertEqual(inspect(text, fit_px, baseline, (W,H), SAFE)[1], 0)
            for larger in range(fit_px+1, size+1):
                self.assertGreater(inspect(text,larger,baseline,(W,H),SAFE)[1],0)
    return test

class PreflightTests(unittest.TestCase):
    pass

for case in CASES:
    setattr(PreflightTests, "test_" + case[0].replace(" ","_"), make_test(case))

if __name__ == "__main__":
    unittest.main()
