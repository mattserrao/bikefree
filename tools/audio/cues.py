from synth import *; from music import CY,CJ,TI,BD
# one family: D major, the menu piece's own instruments
def c(beats,f,lufs=None,rev=1.8,peak=.7):
    s=Song(120,beats,4,tail=5); o=s.n; h=s.hit; s.n=lambda i,x,b,*a,**k:o(i,x,b+1,*a,**k); s.hit=lambda p,b,*a,**k:h(p,b+1,*a,**k); f(s); y=s.mix(rev,.8,loop=False,lufs=None); e=np.abs(y).max(1); end=np.where(e>e.max()*.004)[0].max(); st=max(0,int(np.argmax(e>e.max()*.02))-200); y=y[st:end+1]
    k=min(len(y)//3,SR//2); y[-k:]*=np.linspace(1,0,k)[:,None]; return (y/np.abs(y).max()*peak).astype(np.float32)
def countdown(s):
    for b in(0,2,4): s.n('mar','D5',b,.5,.5,1,0,0)
    for x,p in(('D5',-.2),('F#5',0),('A5',.2)): s.n('chime',x,6,3,.6,.7,p,0)
    s.n('mar','D6',6,.6,.8,1,0,0)
def segment(s):
    for i,x in enumerate(['A4','D5','E5']): s.n('vibes',x,i*.33,2.5,.6,1,-.2+.2*i,.002)
def best(s):
    for i,x in enumerate(['D4','F#4','A4','D5','F#5','A5','D6']): s.n('harp',x,i*.13,4,.6,.7,-.4+.13*i,.002)
    for x in('D5','A5'): s.n('vibes',x,1,4,.65,.7,.1,0)
    s.n('glock','F#6',1.0,3,.5,.3,.2,0)
def achievement(s):
    for b,x in((0,'A4'),(.5,'D5'),(1,'F#5'),(1.5,'A5')): s.n('vibes',x,b,3,.65,.9,0,.002)
    for x in('D3','A3'): s.n('piano',x,1.5,4,.45,.8,-.1,0)
    s.n('glock','D6',1.5,3,.5,.35,.15,0)
def level(s):
    for i,ch in enumerate((['G3','B3','D4'],['A3','C#4','E4'],['D4','F#4','A4'])):
        d=[1,1,4][i]
        for x in ch: s.n('hn',x,i,d,.6+.1*i,.55,.1,.003); s.n('vla',x,i,d+.2,.6,.45,.3,.003)
        s.n('cbs',['G1','A1','D2'][i],i,d,.6,.8,0,.002)
    for x in('A5','D5','F#5'): s.n('vln',x,2,4,.6,.4,-.3,0)
    for j,x in enumerate(['D5','F#5','A5','D6']): s.n('harp',x,2+j*.1,3,.7,.5,.3,0)
    s.hit(CY+'susCymb1_hit_mp1.wav',2,.18,0,.4,3)
def finish(s):
    for i,(b,ch) in enumerate(((0,['D4','F#4','A4']),(.75,['D4','F#4','A4']),(1.0,['G4','B4','D5']),(2,['A4','C#5','E5']),(3,['D4','F#4','A4','D5']))):
        for x in ch: s.n('hn',nm(x)-(12 if nm(x)>74 else 0),b,[.6,.25,.9,.9,5][i],.7,.5,.1,.003); s.n('vln',nm(x)+12 if nm(x)<70 else nm(x),b,[.6,.3,1,1,5][i],.65,.35,-.3,.003)
        s.n('cbs',['D2','D2','G1','A1','D2'][i],b,[.7,.2,1,1,5][i],.7,.9,0,0)
    s.hit(BD+'BDrumNew_hit_v5_rr1*.wav',3,.6,0,.3); s.hit(CY+'susCymb1_hit_f1.wav',3,.28,0,.4,4)
    for j,x in enumerate(['D4','A4','D5','F#5','A5','D6']): s.n('harp',x,3+j*.12,4,.75,.6,.3,0)
def lap(s):
    for b in(0,.55,1.1): s.n('chime','A6',b,2.5,.8,1,0,.004); s.n('glock','E6',b,1.5,.8,.25,0,.004)
def step_up(s): s.n('mar','A4',0,.5,.6,1,0,0); s.n('mar','D5',.3,.6,.75,1,0,0); s.n('vibes','D5',.3,1.5,.5,.5,0,0)
def step_down(s): s.n('mar','D5',0,.5,.6,1,0,0); s.n('mar','A4',.3,.6,.6,1,0,0); s.n('vibes','A4',.3,1.5,.4,.5,0,0)
L={'countdown':(countdown,.6),'segment':(segment,.5),'best':(best,.6),'achievement':(achievement,.6),'level':(level,.7),'finish':(finish,.75),'lap':(lap,.55),'step_up':(step_up,.5),'step_down':(step_down,.5)}
for k,(f,p) in L.items(): y=c(10,f,peak=p); sf.write(f'out/cue_{k}.wav',y,SR); print(k,round(len(y)/SR,2))
