import json,re,glob,difflib,numpy as np,sys
from script3 import lines; from scan import load; from faster_whisper import WhisperModel
sys.argv=['x']; from nat import feat
w=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2); AC=json.load(open('acc5.json'))
N=lambda s:re.sub(r"[^a-z0-9' ]",' ',s.lower().replace('10','ten').replace('60','sixty')).split(); P=json.load(open('pick4.json')); Q=[]
def syl(s): return sum(max(1,len(re.findall(r'[aeiouy]+',re.sub(r'e$','',x)))) for x in re.sub(r"[^a-z ]",'',s.lower()).split())
L={n:(r,t,e) for n,r,t,e,_,new in lines() if new}; T=dict(L)
for n,(r,t,e) in T.items():
  C=[]
  for f in sorted(glob.glob(f'r5/{n}.[0-9].wav')):
    x=load(f)[:,0].copy(); talk,med,top,rng,*_=feat(f); rate=syl(t)/talk; h=' '.join(q.text.strip() for q in w.transcribe(x,condition_on_previous_text=False)[0]); m=difflib.SequenceMatcher(None,N(t),N(h)).ratio(); a=AC[f[3:-4]]; hot=e>=.8; want=6. if hot else 5.2
    s=80*min(0,m-.92)-3*max(0,abs(rate-want)-.5)+.35*rng+(6*a['england']-4*max(a['us'],a['canada'],0)); lim=(300,185)[r=='B']
    if hot: s+=min(3,(top/(370 if r=='A' else 230)-1)*10)-.06*max(0,med-lim)
    C.append((round(s,1),f,round(m,2),round(rate,1),round(med),round(top),round(rng),a['england'],h))
  if not C: continue
  b=max(C); P[n]=b[1]; Q.append(b); print(n,b[1][-5]+'/'+str(len(C)),*b[2:8],('| '+b[8] if b[2]<.93 or n.startswith('last-2') else ''))
json.dump(P,open('pick5.json','w')); H=[q for q in Q if q[5]>330]; print('mean rate',np.mean([q[3] for q in Q]).round(1),'mean pitch',np.mean([q[4] for q in Q]).round())
for k in range(3):
  x=load(f'r5/count.{k}.wav')[:,0].copy(); print('count',k,[round(float(v)) for v in feat(f'r5/count.{k}.wav')[1:4]],AC[f'count.{k}']['england'],[(u.word.strip(),round(float(u.start),2),round(float(u.end),2)) for q in w.transcribe(x,word_timestamps=True)[0] for u in q.words])
