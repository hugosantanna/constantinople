"""Vines Lane shares three costumes with the Mese shop, never its workstations."""
import unittest

from check_hill_routes import bakery_stations


class Stations(unittest.TestCase):
    def setUp(self):
        names = ('BreadSeller', 'BreadBuyer', 'Kneader')
        self.friends = [dict(key=key, at=[264., -43. + i, -15.58]) for i, key in enumerate(names)]
        self.mese = [(key, (-13755., 13297. + i * 112., -40.), 0, 1.) for i, key in enumerate((*names, 'OvenHand'))]
        self.home = [(f['key'], tuple(100 * v for v in f['at']), 0, 1.) for f in self.friends]

    def test_older_maps(self):
        self.assertEqual(bakery_stations(self.mese), (4, 0))
        with self.assertRaises(AssertionError):
            bakery_stations(self.mese + self.home)

    def test_order_does_not_bind_the_seller(self):
        for rows in (self.mese + self.home, self.home + self.mese):
            self.assertEqual(bakery_stations(rows, self.friends), (4, 3))

    def test_duplicate_missing_or_misplaced(self):
        rows = self.mese + self.home
        for bad in (rows + self.home[:1], rows + self.mese[:1], rows[1:], rows[:-1],
                    rows[:-1] + [('Kneader', (26400., -4100., -1458.), 0, 1.)],
                    [('BreadSeller', (-13745., 13297., -40.), 0, 1.)] + rows[1:]):
            with self.subTest(records=bad), self.assertRaises(AssertionError):
                bakery_stations(bad, self.friends)

    def test_outside_boundary_or_wrong_shift(self):
        key, at, *_ = self.home[-1]
        for flags, margin in ((0, 0.), (1, 1.)):
            with self.assertRaises(AssertionError):
                bakery_stations(self.mese + self.home[:-1] + [(key, at, flags, margin)], self.friends)


if __name__ == '__main__':
    unittest.main()
