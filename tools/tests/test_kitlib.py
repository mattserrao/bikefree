"""Do the routes' folders still hand on the shared helpers of tools/kitlib/ under their old names, as the very same objects? Run by test/pipeline-wave2.test.mjs, or alone:
python3 -m unittest discover -s tools/tests -p test_kitlib.py"""
import importlib, os, sys, unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)
try:
    import numpy as np
    import PIL, scipy  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False
FROM = {'paris.street_kit': ('forms', 'tint runs write face tbox turned'), 'falls.kit': ('mesh', 'b64 mix hexed noise lump pack SCALE LICH'), 'linncove.kit': ('mesh', 'hue hexed mix lump person pack SCALE'),
        'paine.ground': ('ground', 'noise'), 'hunza.ground': ('ground', 'noise')}      # (the folder's module: the kitlib file, its names; linncove's LICH is a colour of its own)


@unittest.skipUnless(HAVE, 'needs numpy, scipy and Pillow')
class Kitlib(unittest.TestCase):
    def setUp(self): path = sys.path[:]; self.addCleanup(lambda: sys.path.__setitem__(slice(None), path))      # (the kits put folders of their own on it)

    def test_the_old_names_are_the_same_objects(self):
        for module, (lib, names) in FROM.items():
            M, L = importlib.import_module(module), importlib.import_module(f'kitlib.{lib}')
            for n in names.split():
                with self.subTest(module=module, name=n): self.assertIs(getattr(M, n), getattr(L, n))

    def test_the_two_noises_stay_apart(self):
        from kitlib import ground, mesh
        self.assertIsNot(ground.noise, mesh.noise); x = np.linspace(-300, 300, 50); v = ground.noise(x, x[::-1], 41, 2); self.assertEqual(v.shape, x.shape); self.assertLessEqual(float(np.abs(v).max()), 1)


if __name__ == '__main__': unittest.main()
