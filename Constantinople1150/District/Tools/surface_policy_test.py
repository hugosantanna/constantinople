"""Regression tests for continuous wood fibres versus bounded artwork."""
import unittest
from surface_policy import addressing, check_architecture


class TextureBoundaries(unittest.TestCase):
    def test_static_fittings(self):
        materials = {'Mulberry': {}, 'Flax': {}, 'MadderWool': {'person': True}}
        def inspect(key):
            check_architecture({'FH_ManganaFittings': {'materials': ['Flax', key]}}, materials)
        inspect('Mulberry')
        with self.assertRaisesRegex(ValueError, 'FH_ManganaFittings.*MadderWool'):
            inspect('MadderWool')
        with self.assertRaisesRegex(ValueError, 'FH_ManganaFittings.*MissingLinen'):
            inspect('MissingLinen')

    def test_wood(self):
        for suffix,kind in (('_C','Color'),('_M','Masks'),('_N','Normal')):
            self.assertEqual(addressing('Panel'+suffix,kind),('wrap','wrap',False,'07'))
            self.assertEqual(addressing('FH_DwellingWood'+suffix,kind)[:3],('wrap','wrap',False))

    def test_paintings(self):
        self.assertEqual(addressing('FH_TackPaint_C','Color'),('clamp','clamp',False,'01'))
        self.assertEqual(addressing('Panel_Apse_C','Color'),('clamp','clamp',True,'06'))
        self.assertEqual(addressing('Panel_SilverVine_C','Color'),('wrap','clamp',True,'06'))

    def test_trim(self):
        self.assertEqual(addressing('Bay_VaultLight_7_C','Color'),('clamp','clamp',True,'06'))
        self.assertEqual(addressing('Bay_VaultLight_7_M','Masks'),('clamp','clamp',False,'05'))


if __name__=='__main__':
    unittest.main()
