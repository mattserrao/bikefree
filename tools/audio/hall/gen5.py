import torch,os,soundfile as sf
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
from script3 import lines
m=ChatterboxTTS.from_pretrained('cpu')
J=[(n,w,t,e) for n,w,t,e,g,new in lines() if new]+[('count','A',"Ten! Nine! Eight! Seven! Six! Five! Four! Three! Two! One!",.95)]
G=[]
for n,w,t,e in J:
  if w=='B': continue
  for k in range(3 if e>=.8 else 2): G.append((k,n,w,t,e,'isa'))
for n,w,t,e in J:
  if False:
    for k in range(2): G.append((k,'isa-'+n,w,t,e,'isa'))
R={'emma':['cast/slow-emma.wav','v4/c-emma-1.0-2.wav','v4/d-emma-slow2.wav'],'isa':['cast/slow-isabella.wav','v4/c-isabella-1.0-1.wav','v4/d-isa-slow2.wav'],'george':['ref-george.wav']*3}
G.sort(key=lambda g:(g[0],g[5],g[4]>=.8)); last=None
for k,n,w,t,e,v in G:
  f=f'r5/{n}.{k}.wav'
  if os.path.exists(f): continue
  hot=e>=.8; ref=R[v][k] if hot else R[v][0]; ex=1.05+.75*(e-.8) if hot else .45+.6*e
  if ref!=last: m.prepare_conditionals(ref,exaggeration=ex); last=ref
  torch.manual_seed(300+17*k+len(t)); x=m.generate(t,exaggeration=ex,cfg_weight=.3 if hot else .38,temperature=.8); sf.write(f,x.squeeze().numpy(),m.sr); print('OK',n,k,round(x.shape[-1]/m.sr,1),flush=True)
print('ALLDONE',len(G),flush=True)
