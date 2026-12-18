"""Before and after: the cost table with what is over the limits and why, and contact sheets of pairs. [route polish, 18 Dec 2026]
   python3 tools/polish/compare.py <before folder> <after folder> fuji [--sheet out.jpg] [--light]
Folders as photos.sh makes them (<folder>/<route>/<metre>.jpg, shots*.json). --light: both folders hold Light photos (limit +10 % and 220 draws / 1.5 M
triangles; Balanced: +15 % and 260 draws). Below 120 draws or 700,000 triangles the percentage is not a fault. The sheet: before left, after right, two pairs a row, in pages of 12."""
import glob, json, os, sys
b, a, rid = sys.argv[1:4]; light = '--light' in sys.argv; CALLS, TRIS, PCT = (220, 1.5e6, .10) if light else (260, 1e9, .15)
def shots(d):
    out = {}
    for f in sorted(glob.glob(f'{d}/{rid}/shots*.json'), key=os.path.getmtime):
        for s in json.load(open(f))['shots']: out[(s['atM'], s.get('yaw') or 0)] = s
    return out
B, A = shots(b), shots(a); bad = 0
for k in sorted(A):
    s, o = A[k], B.get(k); c, t = s.get('calls') or 0, s.get('triangles') or 0; line = f"{k[0]:6}{'@' + str(k[1]) if k[1] else '':5} {c:4} draws {t / 1e3:6.0f}k tris"; over = []
    if o and o.get('calls'):
        dc, dt = c / o['calls'] - 1, t / o['triangles'] - 1; line += f'   {dc:+5.0%} {dt:+5.0%}'
        if dc > PCT and c > 120: over.append('draws')
        if dt > PCT and t > 7e5: over.append('triangles')
    if c > CALLS: over.append('draws')
    if t > TRIS: over.append('triangles')
    print(line + (f"   OVER: {', '.join(dict.fromkeys(over))}" if over else ''))
    if over and s.get('costs'):
        bad += 1; old = {x[0]: x for L in ((o or {}).get('costs') or {}).values() for x in L}
        for w in dict.fromkeys(over):
            i = 1 if w == 'draws' else 2; print('          ' + ' · '.join(f"{x[0]} {x[i]}{'' if x[0] not in old else f' (was {old[x[0]][i]})'}" for x in s['costs']['calls' if i == 1 else 'triangles'][:6]))
print(f'{bad} over the limits of {len(A)}')
if '--sheet' in sys.argv:
    from PIL import Image, ImageDraw
    out = sys.argv[sys.argv.index('--sheet') + 1]; W, H = 480, 270; K = sorted(A, key=lambda k: (k[0], k[1])); name = lambda k: f"{k[0]}{'@' + str(k[1]) if k[1] else ''}.jpg"
    for p in range(0, len(K), 12):
        part = K[p:p + 12]; im = Image.new('RGB', (W * 4, H * -(-len(part) // 2)))
        for n, k in enumerate(part):
            for j, d in enumerate((b, a)):
                f = f'{d}/{rid}/{name(k)}'
                if os.path.exists(f): t = Image.open(f).resize((W, H), 3); ImageDraw.Draw(t).text((6, 5), f"{name(k)[:-4]} {'before' if j == 0 else 'after'}", fill='white', stroke_width=2, stroke_fill='black'); im.paste(t, ((n % 2 * 2 + j) * W, n // 2 * H))
        f = out if len(K) <= 12 else out.replace('.jpg', f'-{p // 12 + 1}.jpg'); im.save(f, quality=88); print(f)
