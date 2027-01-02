"""Does `tools/new_region.py start --single` write a route that loads and runs, and never write over a file? All in a temporary folder. Run by test/pipeline-wave2.test.mjs, or alone:
python3 -m unittest discover -s tools/tests -p test_scaffold.py"""
import ast, contextlib, io, os, subprocess, sys, tempfile, unittest

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)
try:
    import numpy, PIL, scipy  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False
FILES = ['zzztest_scenes.py', *(f'zzztest/{f}.py' for f in ('__init__', 'ground', 'kit', 'life', 'light', 'plan', 'scene'))]
RUN = """
import zzztest_scenes as Z, route_scene, italy_scenes
from zzztest import plan, kit
assert list(Z.SCENES) == ['zzztest'] and route_scene.base is italy_scenes.base
plain = route_scene.base('zzztest', "O'Test \\"Hill\\"", 'Nowhere, Norway', '', Z.zzztest()['seed'])
S = Z.SCENES['zzztest'](); assert S == plain, 'the empty parts changed the scene'
assert plan.chapter(500) == 'Start'
kit.KIT['zz_stone'] = lambda far: None; assert Z.zzztest()['kits'] == [*plain['kits'], 'models/zzztest/zzztest.json']
"""


class Scaffold(unittest.TestCase):
    def setUp(self):
        here = os.getcwd(); self.addCleanup(os.chdir, here)      # (new_region.py goes to the repo's root when it loads)
        import new_region
        self.N = new_region; t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.root = t.name; self.tools = os.path.join(t.name, 'tools')

    def write(self, *a):
        with contextlib.redirect_stdout(io.StringIO()): self.N.start_single(*a, root=self.root)

    def texts(self):
        out = {}
        for d, _, fs in os.walk(self.tools):
            for f in fs:
                with open(os.path.join(d, f), encoding='utf8') as q: out[os.path.relpath(os.path.join(d, f), self.tools)] = q.read()
        return out

    def test_every_file_is_there_and_reads_as_python(self):
        self.write('zzztest', 'O\'Test "Hill"', 'Nowhere, Norway'); T = self.texts(); self.assertEqual(sorted(T), sorted(FILES))
        for f, t in T.items():
            with self.subTest(file=f): self.assertTrue(ast.get_docstring(ast.parse(t))); self.assertNotIn('TODO', t); self.assertNotIn('{{', t)

    @unittest.skipUnless(HAVE, 'needs numpy, scipy and Pillow')
    def test_it_runs_before_there_is_a_road(self):
        self.write('zzztest', 'O\'Test "Hill"', 'Nowhere, Norway')
        r = subprocess.run([sys.executable, '-c', RUN], cwd=self.root, capture_output=True, text=True, env={**os.environ, 'PYTHONPATH': os.pathsep.join((self.tools, TOOLS)), 'PYTHONDONTWRITEBYTECODE': '1', 'BIKEFREE_OFFLINE': '1'}); self.assertEqual(r.returncode, 0, r.stderr)

    def test_it_never_writes_over_a_file(self):
        os.makedirs(os.path.join(self.tools, 'zzztest')); mine = os.path.join(self.tools, 'zzztest', 'plan.py')
        with open(mine, 'w') as q: q.write('mine')
        with self.assertRaises(SystemExit): self.write('zzztest', 'Test')
        self.assertEqual(self.texts(), {os.path.join('zzztest', 'plan.py'): 'mine'})
        for bad in ('Zzz', 'a-b', '../a', '1a'):
            with self.subTest(id=bad), self.assertRaises(SystemExit): self.write(bad, 'Test')


if __name__ == '__main__': unittest.main()
