"""What Big Sur's two model files share: colours, packing."""
import importlib.util, os
import numpy as np
from pittsburgh_kit import rgb
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_s = importlib.util.spec_from_file_location('vxkit', os.path.join(ROOT, 'tools', 'ventoux', 'kit.py')); V = importlib.util.module_from_spec(_s); _s.loader.exec_module(V)
bed, pack, SCALE = V.bed, V.pack, V.SCALE
arr = lambda c: rgb(c) if isinstance(c, str) else np.asarray(c, float)
hexed = lambda c: c if isinstance(c, str) else '#%02x%02x%02x' % tuple(int(v) for v in np.clip(c, 0, 255))
mix = lambda a, b, k: hexed(arr(a) * (1 - k) + arr(b) * k)
