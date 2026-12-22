"""Check the two north-up region maps and the actual C++ lookup without Unreal.

Run python -B visitor_districts_test.py. With g++ or clang++ on the
path, the last check also exercises the production lookup on a dense grid.
"""
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import visitor_districts as atlas

# The axes used by Regia are rotated from the site's north-up atlas.
def north(x, y):
    angle = math.radians(33.5)
    c, s = math.cos(angle), math.sin(angle)
    return x*c-y*s, x*s+y*c


class Districts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = json.loads(atlas.SOURCE.read_bytes())['districts']
        cls.charts = {}
        for edition in ('hill', 'city'):
            cls.charts[edition] = {
                row['id']: unary_union([Polygon(ring) for ring in atlas.rings(row[edition])])
                for row in cls.entries if edition in row}

    def test_rebuild(self):
        atlas.headers()
        self.assertEqual(len(self.charts['hill']), 6)
        self.assertEqual(len(self.charts['city']), 11)
        palace = next(d for d in self.entries if d['id'] == 'east-gardens')
        self.assertEqual((palace['en'], palace['pt']), ('Palace Complex', 'Complexo Palaciano'))
        for chart in self.charts.values():
            for geom in chart.values():
                self.assertTrue(geom.is_valid)
            self.assertAlmostEqual(sum(v.area for v in chart.values()), unary_union(list(chart.values())).area, delta=1)

    def test_first_hill(self):
        # The four launch points, two ends of the Mese, Hagia Sophia,
        # the upper Acropolis, the monastery and both sides of the Chalke.
        chart = self.charts['hill']
        for x, y, key in [(148, 405, 'east-gardens'), (-46, 231.3, 'east-gardens'),
                          (9.76, 342, 'east-gardens'), (57.57979, 754.55849, 'marmara'),
                          (-128, 116, 'mese'), (-216.95, 141.88, 'mese'),
                          (0, 0, 'first-hill'), (316.916, -547.58, 'mangana')]:
            self.assertTrue(chart[key].covers(Point(*north(x, y))), (x, y, key))
        for e, s, key in [(-93.23, 70.2, 'first-hill'), (-47.73, 159.08, 'east-gardens'),
                          (513, -414, 'acropolis'), (-381.14, 242.98, 'marmara')]:
            self.assertTrue(chart[key].covers(Point(e, s)), (e, s, key))
        pier = Point(*north(476.289625, -410.582252))
        self.assertTrue(55 < chart['mangana'].distance(pier) < 57)

    def test_fill(self):
        for row in self.entries:
            if 'hill' not in row:
                continue
            for ring in atlas.rings(row['hill']):
                faces = atlas.triangles(ring)
                actual = unary_union([Polygon([ring[j] for j in faces[i:i+3]])
                                      for i in range(0, len(faces), 3)])
                self.assertLess(Polygon(ring).symmetric_difference(actual).area, 1e-6)

    def test_native_lookup(self):
        compiler = shutil.which('g++') or shutil.which('clang++')
        if not compiler:
            self.skipTest('Native comparison requires a C++17 compiler')
        code = r'''
#include <iostream>
using TCHAR=wchar_t;
#define TEXT(S) L##S
#include "VisitorDistricts.h"
int main(){
    int hill;
    RegiaAtlas::FMetres p;
    while(std::cin >> hill >> p.East >> p.South){
        const auto* r=RegiaAtlas::Locate(p,hill!=0);
        std::cout<<(r?r->Id:"water")<<"\n";
    }
}
'''
        requests, expected = [], []
        for is_hill, edition in enumerate(('city', 'hill')):
            chart = self.charts[edition]
            xmin, ymin, xmax, ymax = unary_union(list(chart.values())).bounds
            points = [v.representative_point() for v in chart.values()]
            points += [Point(*north(476.289625, -410.582252)), Point(9000, 9000)]
            spacing = 21 if is_hill else 90
            points += [Point(x+.113, y+.017)
                       for x in range(int(xmin)-90, int(xmax)+90, spacing)
                       for y in range(int(ymin)-90, int(ymax)+90, spacing)]
            for point in points:
                gap, owner = min((v.distance(point), k) for k, v in chart.items())
                # Do not assert a priority between equidistant shore corners.
                if sum(abs(v.distance(point)-gap) < 1e-7 for v in chart.values()) > 1:
                    continue
                requests.append(f'{is_hill} {point.x} {point.y}\n')
                expected.append(owner if gap < 70 else 'water')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path/'check.cpp').write_text(code, encoding='utf8')
            exe = path/'district-test.exe'
            subprocess.run([compiler, '-std=c++17', '-I', str(atlas.TARGET.parent),
                            str(path/'check.cpp'), '-o', str(exe)], check=True)
            actual = subprocess.run([str(exe)], input=''.join(requests), text=True,
                                    capture_output=True, check=True).stdout.splitlines()
        self.assertEqual(len(expected), len(actual))
        for query, response, want in zip(requests, actual, expected):
            self.assertEqual(response, want, query)
        print(f'{len(expected):,} native lookups matched the two visitor maps.')


if __name__ == '__main__':
    unittest.main()
