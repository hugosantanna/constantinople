"""Offline city and First Hill plan geometry checks. Run in District/Tools after merging Guide.cpp."""

import math
from pathlib import Path
import re
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Source" / "Regia"


def rows(code, table):
    body = code.split(table + "[", 1)[1].split("};", 1)[0]
    return [tuple(float(v.strip().rstrip("f")) for v in row.split(","))
            for row in re.findall(r"\{([^{}]+)\}", body)]


def rect_gap(point, box):
    x, y = point
    a, b, w, h = box
    return math.hypot(max(a-x, x-a-w, 0), max(b-y, y-b-h, 0))


class MapGeometry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide = (SOURCE / "Guide.cpp").read_text("utf-8-sig")
        cls.hill = (SOURCE / "HillMap.inl").read_text("utf-8-sig")
        cls.pins = rows(cls.hill, "HillPins")
        cls.visits = rows(cls.hill, "HillVisits")
        cls.buttons = rows(cls.hill, "HillButtons")
        stops = (SOURCE / "Destinations.inl").read_text("utf-8-sig")
        cls.old = [r[-2:] for r in rows("Places[]={" + stops + "};", "Places")]
        cls.rim = rows("Rim[]={" + (SOURCE / "HillBounds.inl").read_text("utf-8-sig") + "};", "Rim")

    def test_street_map_stays_above_the_cistern(self):
        # When help is open the room yields View to the guide. Both ways
        # into the map and both bookmark actions must still be blocked.
        guide = re.sub(r"\s+", "", self.guide)
        self.assertIn("constboolByPad=Press(EKeys::Gamepad_Special_Left);", guide)
        self.assertIn("constboolTogglePlan=Press(EKeys::M)||ByPad;", guide)
        guard = ("if(BelowHill()&&(TogglePlan||Press(EKeys::F5)||Press(EKeys::F9)||"
                 "(!bOptions&&(Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::Gamepad_DPad_Right)))))returntrue;")
        self.assertIn(guard + "if(TogglePlan){bMap=!bMap;", guide)
        # Settings consumes D-pad changes before the surface save handler.
        panel = guide.index("if(bOptions){usingnamespaceRegiaGuide;")
        self.assertLess(guide.index(guard), panel)
        self.assertLess(panel, guide.index("SaveSpot(V,PC)"))
        controls = guide[panel:guide.index("if(bMap){", panel)]
        for arrow in ("Left", "Right"):
            self.assertIn("Gamepad_DPad_" + arrow, controls)
        self.assertIn("Preferences.Change(Direction)", controls)
        room = (SOURCE / "HillInterior.cpp").read_text("utf-8-sig")
        self.assertIn("Key(EKeys::R)||Key(EKeys::Gamepad_Special_Left)", re.sub(r"\s+", "", room))

    def test_seal_hit_targets(self):
        for hill, points in ((False, self.old), (True, self.pins)):
            offsets = rows(self.guide, "HillOffsets" if hill else "Offsets")
            self.assertEqual((len(points), len(offsets)), (11, 11))
            for i, ((x, y), (a, b, c, d)) in enumerate(zip(points, offsets)):
                with self.subTest(hill=hill, stop=i):
                    # At least one candidate clears the visitor exclusion disc.
                    self.assertGreaterEqual(math.hypot(a-c, b-d), 2*64)
                    for mark in ((x+a, y+b), (x+c, y+d)):
                        self.assertTrue(645+23 < mark[0] < 2022-23 and 49 < mark[1] < 1103)
                        for pin in points + (self.visits if hill else [(1452, 543)]):
                            self.assertGreater(math.dist(mark, pin), 23+(27 if hill else 32))
                        if hill:
                            for box in self.buttons:
                                self.assertGreater(rect_gap(mark, box), 23)

    def test_cards_and_shortcuts(self):
        coords = [tuple(map(float, re.search(fr"{key}=Hill\?(\d+)\.f:(\d+)\.f", self.guide).groups()))
                  for key in ("L", "Top", "W", "Height")]
        for idx, (x, y, width, height) in enumerate(zip(*coords)):
            box = x-3, y-2, width+6, height+7
            controls = self.buttons if idx == 0 else [(1572, 463, 404, 178), (1496, 666, 480, 198)]
            for left, top, w, h in controls:
                self.assertTrue(left+w < box[0] or top+h < box[1] or
                                left > box[0]+box[2] or top > box[1]+box[3])
            for pin in (self.pins + self.visits if idx == 0 else self.old + [(1452, 543)]):
                self.assertGreater(rect_gap(pin, box), 32)
            if idx == 0:
                self.assertGreater(rect_gap((771, 151), box), 45)  # Compass
                self.assertLess(box[1]+box[3], 241)  # Upper market label
                for a, b in zip(self.rim, self.rim[1:] + self.rim[:1]):
                    for j in range(201):
                        p = [u+(v-u)*j/200 for u, v in zip(a, b)]
                        self.assertGreater(rect_gap(self.project(*p), box), 28)

    def project(self, x, y, chart="Map"):
        def read(key):
            return float(re.search(fr"Hill{key}=([\d.]+)", self.hill)[1])
        c, s, k = read("Cos"), read("Sin"), read(chart+"Scale")
        return read(chart+"X")+(c*x-s*y)*k, read(chart+"Y")+(s*x+c*y)*k

    def test_common_north_and_letterbox(self):
        for chart in ("Map", "Local"):
            x, y = self.project(0, 0, chart)
            u, v = self.project(1, 0, chart)
            self.assertAlmostEqual(math.degrees(math.atan2(v-y, u-x)), 33.5, places=4)
        for w, h in ((1600, 900), (900, 1050), (2560, 1080)):
            k = min(w/2048, h/1152)
            for x, y in self.old + self.pins + self.visits:
                px, py = (w-2048*k)/2+x*k, (h-1152*k)/2+y*k
                self.assertAlmostEqual((px-w/2)/k+1024, x)
                self.assertAlmostEqual((py-h/2)/k+576, y)


if __name__ == "__main__":
    unittest.main()
