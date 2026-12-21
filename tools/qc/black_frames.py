"""Black pictures in a strip sheet (a lost WebGL context): python3 tools/qc/black_frames.py out/qc/<id>/strip.jpg [pictures] → count; exit 1 if any. [route QC]
The sheet has 4 columns (strip.mjs default); the empty cells after the last picture are not counted."""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('L'); cols = 4; n = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 6; w = im.width // cols; h = round(w * 9 / 16); bad = []
for j in range(im.height // h):
    for i in range(cols):
        t = im.crop((i * w, j * h + 22, (i + 1) * w, (j + 1) * h)); px = list(t.get_flattened_data() if hasattr(t, 'get_flattened_data') else t.getdata()); m = sum(px) / len(px)
        if m < 6 and j * cols + i < n: bad.append(j * cols + i)
last = max(bad) if bad else -1
print(f'{len(bad)} black of {(im.height // h) * cols} (frames {bad[:10]})'); sys.exit(1 if bad else 0)
