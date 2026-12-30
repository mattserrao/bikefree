from lib import *
def wide(f,a,b,off):  # mono tape made wide: two different passages left and right
  L=raw(f,a,b)[:,0]; R=raw(f,a+off,b+off)[:,0]; n=min(len(L),len(R)); x=np.stack([L[:n],R[:n]],1); return x*.85+x[:,::-1]*.15
def mix(*p):
  n=min(len(x) for x,_ in p); return sum(lev(x[:n],g) for x,g in p)
H='hockey.mp3'
hk=lambda a,b: filt(raw(H,a,b),70)
def loopfix(x,xf=2.):  # tail blended into the head, so it repeats without a seam
  n=int(xf*SR); t=np.linspace(0,np.pi/2,n)[:,None]; y=x[:-n].copy(); y[:n]=x[:n]*np.sin(t)+x[-n:]*np.cos(t); return y
def tame(x,k=2.2):  # hold sudden knocks (pucks, sticks) down to the level around them
  from scipy.ndimage import uniform_filter1d
  e=np.sqrt(uniform_filter1d((x**2).mean(1),int(.02*SR))); s=np.sqrt(uniform_filter1d((x**2).mean(1),int(1.5*SR))); g=np.minimum(1,k*s/np.maximum(e,1e-9)); g=uniform_filter1d(g,int(.01*SR)); return x*g[:,None]
