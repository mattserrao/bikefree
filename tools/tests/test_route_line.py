"""Does the shared road line (tools/route_line.py) give what the routes' own way.py files give, within a centimetre? Run by test/pipeline-wave2.test.mjs, or alone:
python3 -m unittest discover -s tools/tests -p test_route_line.py"""
import importlib, os, sys, unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)
try:
    import numpy as np
    import scipy  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False
ROUTES = ('deathroad', 'hardknott', 'teide', 'angliru', 'fuji', 'sacalobra')      # (monza, lasvegas and meteora keep another shape of line.json, or no way.py to hold this against)


@unittest.skipUnless(HAVE, 'needs numpy and scipy')
class RouteLine(unittest.TestCase):
    def test_same_as_the_routes_own(self):
        from unittest import mock
        import route_line
        for r in ROUTES:
            with self.subTest(route=r):
                with mock.patch.object(route_line.Line, 'export', side_effect=AssertionError('the stored line.json was not read')): L = route_line.Line(r)
                W = importlib.import_module(f'{r}.way'); self.assertEqual(L.END, W.END); self.assertEqual((L.LA, L.LO), (W.LA, W.LO))
                for k in 'MXZY':
                    a, b = getattr(L, k), getattr(W, k); self.assertEqual(a.shape, b.shape); self.assertLess(float(np.abs(a - b).max()), .01, k)
                for m in (0, 37, 1234.4, L.END / 2, L.END - 3, L.END, L.END + 50):
                    self.assertLess(np.abs(np.subtract(L.at(m), (*W.plan(m), W.ele(m)))).max(), .01)
                    for lat in (-25, -4, 6, 40):
                        x, z = L.right(m, lat); self.assertLess(np.hypot(*np.subtract((x, z), W.plan(m, lat))), .01)
                        a, n, side, _ = W.near(x, z); self.assertEqual(L.find(x, z)[0], float(n)); self.assertAlmostEqual(L.find(x, z)[1], float(a * side), places=6)
                        self.assertLess(np.hypot(*np.subtract(L.xz(*L.ll(m, lat)), (x, z))), .01)
                    (fx, fz), (rx, rz) = L.frame(m); self.assertAlmostEqual(np.hypot(fx, fz), 1); self.assertAlmostEqual(fx * rx + fz * rz, 0); self.assertGreater(fx * rz - fz * rx, 0)      # (z is south, so right of the way ahead is a turn from x to z)
                m, d = L.find(L.X[:50], L.Z[:50]); self.assertEqual(m.shape, (50,)); self.assertLess(float(np.abs(d).max()), .01)


if __name__ == '__main__': unittest.main()
