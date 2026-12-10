# -*- coding: utf-8 -*-
"""Renders the macros through a real Trac wiki formatter (needs Trac installed)."""
import unittest

try:
    from trac.test import EnvironmentStub, MockRequest
    from trac.web.chrome import web_context
    from trac.wiki.formatter import format_to_html
    from trac.wiki.model import WikiPage
    import tracplunge.macros  # noqa: F401  registers the components
except ImportError:  # pragma: no cover
    EnvironmentStub = None


@unittest.skipIf(EnvironmentStub is None, 'Trac is not installed')
class Macros(unittest.TestCase):
    def setUp(self):
        self.env = EnvironmentStub(enable=['trac.*', 'tracplunge.*'])
        self.ctx = web_context(MockRequest(self.env), WikiPage(self.env, 'WikiStart').resource)

    def html(self, text):
        return str(format_to_html(self.env, self.ctx, text))

    def test_ice(self):
        h = self.html('[[PlungeIce(100,60,50,bag=10)]]')
        self.assertIn('<div class="plungeice"><p class="plungeice-answer">Ice for the plunge: <strong>about 61 lb of ice (7 bags of 10 lb)</strong></p>', h)
        self.assertIn('9,998 BTU to remove', h)
        self.assertIn('not medical advice', h)

    def test_ice_metric_limit(self):
        h = self.html('[[PlungeIce(liters=400,from=15,to=0.5,unit=metric)]]')
        self.assertIn('kg of ice', h)
        self.assertIn('you need a chiller', h)

    def test_tub(self):
        h = self.html('[[PlungeTub(rect,length=60,width=28,height=26,depth=22,body=170)]]')
        self.assertIn('Tub water: <strong>142 gal</strong>', h)
        self.assertIn('so pour 142 gal: it stands 19 in deep', h)

    def test_overflow(self):
        self.assertIn('it will overflow', self.html('[[PlungeTub(barrel,diameter=80,height=70,depth=75,unit=metric)]]'))

    def test_errors(self):
        self.assertIn('Target must be colder than the starting water', self.html('[[PlungeIce(100,50,60)]]'))
        self.assertIn('Dimensions must be positive', self.html('[[PlungeTub(rect,length=60,height=26,depth=22)]]'))
        self.assertIn('gallons must be a number', self.html('[[PlungeIce(gallons=lots,from=60,to=50)]]'))

    def test_macro_list(self):
        h = self.html('[[MacroList(PlungeIce)]]')
        self.assertIn('Shows how much ice it takes', h)


if __name__ == '__main__':
    unittest.main()
