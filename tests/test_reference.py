"""Compares tracplunge.calc with the npm package cold-plunge-calc 1.0.0 on 40 000 cases
(tests/data/reference.jsonl, made by test/dump-reference.js)."""
import json, os, re, unittest
from tracplunge.calc import ice_needed, tub_volume

snake = lambda k: {'heatKJ': 'heat_kj', 'heatBTU': 'heat_btu'}.get(k) or re.sub(r'([A-Z])', lambda m: '_' + m.group(1).lower(), k)
KW = {'iceTemp': 'ice_temp', 'bodyWeight': 'body_weight'}


class Reference(unittest.TestCase):
    def test_all_cases(self):
        n = bad = 0
        with open(os.path.join(os.path.dirname(__file__), 'data', 'reference.jsonl')) as fh:
            for line in fh:
                c = json.loads(line); n += 1
                a = c['a']; o = {KW.get(k, k): v for k, v in a[3].items()}
                try:
                    r = (ice_needed if c['f'] == 'ice' else tub_volume)(*a[:3], **o); err = None
                except ValueError as e:
                    r, err = None, str(e)
                if 'e' in c:
                    bad += err != c['e']; continue
                if err: bad += 1; continue
                for k, want in c['r'].items():
                    got = r[snake(k)]
                    if isinstance(want, (int, float)) and not isinstance(want, bool) and want is not None:
                        bad += abs(got - want) > 1e-9 * (1 + abs(want))
                    else:
                        bad += got != want
        self.assertGreaterEqual(n, 40000)
        self.assertEqual(bad, 0)


if __name__ == '__main__':
    unittest.main()
