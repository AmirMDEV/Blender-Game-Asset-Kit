import unittest
from portable import layout


class LayoutTests(unittest.TestCase):
    def test_bracket(self):
        inputs=(8,163,(-202,38,202,114.5),[(-31,-24,31,24),(-12,0,12,269)],
                [(-29,86,29,106)])
        self.assertEqual((60,114.5),layout.place(*inputs))
        with self.assertRaises(ValueError):
            layout.place(*inputs,flexible=False)

    def test_unchanged_and_impossible(self):
        inputs=(18,4,(0,0,36,30),[(-4,-3,4,3)])
        self.assertEqual((18,4),layout.place(*inputs,[],False))
        with self.assertRaises(ValueError):
            layout.place(*inputs,[(-1,-1,37,31)])
        self.assertEqual((5,6),layout.closest((5,23),[(0,0),(10,0),(10,6),(0,6)]))
