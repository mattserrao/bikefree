from lib import *; from sounds2 import warm
x0=raw('ship.mp3').mean(1); e=np.array([rms(x0[i:i+480]) for i in range(0,len(x0)-480,480)]); d=20*np.log10(e+1e-6)
O=[i/100 for i in range(3,len(d)-120) if d[i]-max(d[i-3:i-1])>8 and d[i]==max(d[i-2:i+8]) and d[i]>-33]; G=[(round(a,2),round(b-a,2)) for a,b in zip(O,O[1:]+[83])]; print(G[:30])
S=[a for a,g in G if g>1.0][:6]; print('use',S)
def ring(name,S,lo=140,sq=0):
  rs=np.random.default_rng(4); x=np.zeros((int(8.5*SR),2)); t=.05;k=0
  q0=[x0[int((a-.012)*SR):int((a+min(1.9,dict((round(p,2),g) for p,g in G)[round(a,2)]-.05))*SR)] for a in S]
  while t<4.4:
    q=q0[k%len(q0)]; q=q/np.abs(q).max(); r=1+rs.normal(0,.0015); q=np.interp(np.arange(0,len(q)-1,r),np.arange(len(q)),q); add(x,fade(q,0,.3),t,(.85 if k%2 else .6)*rs.uniform(.85,1.1),.1); t+=(.21 if k%2 else .265)*rs.uniform(.94,1.07)*np.interp(t,[0,.6,3.4,4.4],[1.12,1,1,1.3]); k+=1
  x=filt(x,lo); out(name,fade(verb(x,.35),0,2),-20)
ring('bell',S)
