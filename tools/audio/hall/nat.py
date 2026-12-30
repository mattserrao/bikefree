# how it is spoken: words a second while talking, pitch, and vocal-tract size (formants rise when a voice is sped up or shifted)
import sys,numpy as np,pyworld as pw
from scan import load
from scipy.linalg import solve_toeplitz
def lpc(w,n):
  r=np.correlate(w,w,"full")[len(w)-1:len(w)+n]; r[0]*=1.0001; return np.append(1,-solve_toeplitz(r[:n],r[1:n+1]))
def feat(f):
  x=load(f)[:,0].astype(float); p,t=pw.harvest(x,16000,f0_floor=80,f0_ceil=700); v=p>0; s=np.log2(p[v])*12; F=[[],[],[]]
  y=np.append(x[0],x[1:]-.97*x[:-1])
  for i in np.where(v)[0][::4]:
    c=int(t[i]*16000); w=y[max(0,c-200):c+200]
    if len(w)<400 or (w**2).mean()<1e-6: continue
    r=np.roots(lpc(w*np.hamming(400),16)); r=r[r.imag>0]; h=np.angle(r)*8000/np.pi; b=-np.log(np.abs(r))*16000/np.pi; h=np.sort(h[(h>250)&(b<400)])
    if len(h)>=4: [F[k].append(h[k+1]) for k in range(3)]
  e=np.array([np.sqrt((x[i:i+320]**2).mean()) for i in range(0,len(x)-320,320)]); talk=(e>.06*e.max()).mean()*len(x)/16000
  return talk,2**(np.median(s)/12),2**(np.percentile(s,95)/12),np.percentile(s,95)-np.percentile(s,5),np.median(F[0]),np.median(F[1]),np.median(F[2])
for a in sys.argv[1:]:
  f,_,n=a.partition('='); q=feat(f); print(f.split('/')[-1].ljust(28),(f'{int(n)/q[0]:.1f} syl/s' if n else '        '),f'pitch {q[1]:.0f} top {q[2]:.0f} range {q[3]:.1f} F2 {q[4]:.0f} F3 {q[5]:.0f} F4 {q[6]:.0f}')
