"""A fast look at a mesh without the game: python3 quick.py out.png mesh.npz (v, f, optional c)"""
import numpy as np, sys
from numba import njit
from PIL import Image
@njit(cache=True)
def draw(P, N, C, f, W, H, out, zb, L):
    for t in range(len(f)):
        a, b, c = f[t]; x0, y0, x1, y1, x2, y2 = P[a,0], P[a,1], P[b,0], P[b,1], P[c,0], P[c,1]; d = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(d) < 1e-9: continue
        for y in range(max(0,int(min(y0,y1,y2))), min(H-1,int(max(y0,y1,y2))+1)+1):
            for x in range(max(0,int(min(x0,x1,x2))), min(W-1,int(max(x0,x1,x2))+1)+1):
                u=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/d; v=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/d; w=1-u-v
                if u<0 or v<0 or w<0: continue
                z=u*P[a,2]+v*P[b,2]+w*P[c,2]
                if z<=zb[y,x]: continue
                zb[y,x]=z; n=N[a]*u+N[b]*v+N[c]*w; l=max(0.,(n*L).sum())*.75+.28+.1*n[1]
                for k in range(3): out[y,x,k]=min(255.,255*l*(C[a,k]*u+C[b,k]*v+C[c,k]*w))
def view(v, n, f, az, el, at, span, W=500, H=640, c=None):
    a, e = np.radians(az), np.radians(el); z = np.array([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]); x = np.cross([0,1,0], z); x /= np.linalg.norm(x); y = np.cross(z, x); q = v - np.array(at); s = H/span; P = np.stack([W/2+q@x*s, H/2-q@y*s, q@z], 1); out = np.full((H,W,3), 150.); zb = np.full((H,W), -1e9)
    l = z*.5+y*.7+x*-.5; draw(P, n, np.full((len(v),3), .8) if c is None else c, f.astype(np.int64), W, H, out, zb, l/np.linalg.norm(l)); return Image.fromarray(out.astype(np.uint8))
def sheet(ims, cols, path): w, h = ims[0].size; s = Image.new('RGB', (w*cols, h*-(-len(ims)//cols))); [s.paste(m, (i%cols*w, i//cols*h)) for i, m in enumerate(ims)]; s.save(path)
