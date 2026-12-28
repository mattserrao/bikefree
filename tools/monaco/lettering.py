#!/usr/bin/env python3
"""Outlines of the letters painted on Monaco's barriers -> tools/monaco/glyphs.json, once. Fonts: Anton, Archivo Black, Bitter, Poppins (all SIL Open Font License 1.1). [monaco polish, 28 Dec 2026]
    python3 tools/monaco/lettering.py <folder with the .ttf files>"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÂÉÈÔÇ&'.- "
def main(src):
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    find = lambda n: next(iter(sorted(glob.glob(os.path.join(src, '**', n), recursive=True))))
    G = {}
    for key, name in (('poster', 'Anton*.ttf'), ('black', 'ArchivoBlack*.ttf'), ('round', 'Poppins-Bold.ttf'), ('swing', 'Poppins-BoldItalic.ttf')):
        fp = FontProperties(fname=find(name)); size = 100; H = TextPath((0, 0), 'H', size, prop=fp).get_extents().height; g = G[key] = {}
        for c in CH:
            if c == ' ': g[c] = [.32, []]; continue
            w = TextPath((0, 0), 'H' + c + 'H', size, prop=fp).get_extents().x1 - TextPath((0, 0), 'HH', size, prop=fp).get_extents().x1; p = TextPath((0, 0), c, size, prop=fp)
            g[c] = [round(w / H, 3), [[[round(float(x) / H, 3), round(float(y) / H, 3)] for x, y in q] for q in p.to_polygons(closed_only=True) if len(q) > 3]]
    json.dump(G, open(os.path.join(HERE, 'glyphs.json'), 'w'), separators=(',', ':'), ensure_ascii=False); print({k: len(v) for k, v in G.items()}, os.path.getsize(os.path.join(HERE, 'glyphs.json')))
if __name__ == '__main__': main(sys.argv[1])
