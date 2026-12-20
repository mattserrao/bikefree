import numpy as np,soundfile as sf,csv,json,glob,sys
from scipy.signal import butter,sosfilt,sosfiltfilt
import synth; synth.SR=44100; SR=44100
names=[r['display_name'] for r in csv.DictReader(open('yam/map.csv'))]; ix={n:i for i,n in enumerate(names)}
meta=json.load(open('raw/meta.json'))
BAD='Speech|Child speech, kid speaking|Conversation|Laughter|Vehicle|Motor vehicle (road)|Car|Truck|Motorcycle|Aircraft|Fixed-wing aircraft, airplane|Helicopter|Siren|Emergency vehicle|Train|Rail transport|Dog|Bark|Music|Walk, footsteps|Run|Clip-clop|Wind noise (microphone)|Cough|Thump, thud|Click|Door'.split('|')
TALK=['Speech','Child speech, kid speaking','Conversation','Music','Siren','Emergency vehicle','Dog','Bark']
C=dict(   # id, length, wanted classes, unwanted, highpass, loudness
 park=(56398,45,'Bird|Outside, rural or natural|Chirp, tweet|Bird vocalization, bird call, bird song|Insect',BAD,110,-27),
 nybirds=(70754,45,'Bird|Chirp, tweet|Bird vocalization, bird call, bird song',BAD,150,-27),
 frogs=(69657,36,'Frog|Croak|Water',TALK,90,-27),
 temple=(70092,45,'Cricket|Insect|Bird|Wild animals',TALK,110,-28),
 templebell=(70093,50,'Bell|Tubular bells|Singing bowl|Chime|Tuning fork',['Speech','Child speech, kid speaking','Conversation'],60,-25),
 moat=(17513,45,'Bird|Outside, rural or natural|Animal',BAD,110,-27),
 tokyostreet=(17506,45,'Outside, urban or manmade|Vehicle|Inside, public space',['Music','Wind noise (microphone)','Thump, thud'],80,-26),
 cowbells=(72847,45,'Cowbell|Bell',TALK+['Rain','Thunder'],120,-27),
 stream=(50749,40,'Stream|Water|Gurgling',TALK,60,-26),
 falls=(73066,40,'Waterfall|Water',TALK,45,-24),
 wind=(59166,45,'Wind|Rustling leaves|Waves, surf',TALK+['Thump, thud','Wind noise (microphone)'],55,-26),
 cicadas=(64818,45,'Cricket|Insect',TALK+['Vehicle'],250,-28),
 pines=(68859,45,'Cricket|Insect|Wild animals|Snake',TALK+['Vehicle'],250,-29),
 surf=(61013,50,'Waves, surf|Ocean',TALK+['Wind noise (microphone)','Boat, Water vehicle'],40,-24),
 pacific=(72249,45,'Waves, surf|Ocean|Bird|Gull, seagull',TALK+['Wind noise (microphone)'],60,-25),
 pebbles=(44764,45,'Waves, surf|Ocean',TALK+['Wind noise (microphone)'],50,-24),
 square=(42104,50,'Outside, urban or manmade|Speech|Inside, public space',['Wind noise (microphone)','Siren'],80,-24),
 metal=(42107,45,'Hammer|Outside, urban or manmade|Tools|Dishes, pots, and pans',['Wind noise (microphone)','Siren','Motorcycle'],80,-26),
 tropics=(34611,45,'Bird|Chirp, tweet|Bird vocalization, bird call, bird song|Insect',BAD,110,-27),
 skylark=(66299,45,'Bird|Chirp, tweet|Bird vocalization, bird call, bird song',BAD,200,-28),
 crowd=(66240,40,'Cheering|Crowd|Applause|Shout|Whoop|Screaming',['Siren','Music','Motorcycle','Honk' if 'Honk' in ix else 'Vehicle'],120,-24),
 crowd2=(54419,45,'Cheering|Crowd|Applause|Clapping|Whoop|Shout|Screaming',['Siren','Music','Vehicle'],110,-24),
 crowd3=(66296,40,'Cheering|Crowd|Applause|Clapping|Whoop|Shout|Screaming|Bicycle',['Siren','Motorcycle','Helicopter'],110,-24),
 crowd4=(27746,40,'Cheering|Crowd|Applause|Clapping|Whoop|Shout|Screaming|Chant',['Siren','Vehicle'],110,-24),
)
info=json.load(open('out/amb.json')) if sys.argv[1:] and glob.glob('out/amb.json') else {}
for k,(i,L,want,bad,hp,lu) in C.items():
    if sys.argv[1:] and k not in sys.argv[1:]: continue
    f=[g for g in glob.glob('wav/*.wav') if f'_{i}_' in g][0]; b=f[4:-4]; sc=np.load(f'yam/{b}.npy'); x,_=sf.read(f,dtype='float32'); X=4
    hop=.48; n=int((L+X)/hop); w=sc[:,[ix[q] for q in want.split('|') if q in ix]].max(1); u=sc[:,[ix[q] for q in bad if q in ix]].max(1)
    m=x.mean(1); e=np.array([20*np.log10(np.sqrt((m[int(t*hop*SR):int(t*hop*SR)+21168]**2).mean())+1e-6) for t in range(len(sc))])
    best=None
    si=sc[:,[ix['Siren'],ix['Emergency vehicle'],ix['Honk'] if 'Honk' in ix else ix['Siren']]].max(1)
    for a in range(2,max(3,len(sc)-n-4)):
        if k=='park' and (a+n)*hop>245: continue
        W,U,Ee=w[a:a+n],u[a:a+n],e[a:a+n]; edge=abs(np.median(Ee[:8])-np.median(Ee[-8:]))
        s=W.mean()-3*si[a:a+n].mean()-1.1*U.mean()-.5*(U>.5).mean()-.02*max(0,Ee.max()-np.median(Ee)-8)-.02*edge-.03*max(0,np.median(Ee)-Ee.min()-14)
        if best is None or s>best[0]: best=(s,a,W.mean(),U.mean(),Ee.max()-np.median(Ee))
    s,a,W,U,pk=best; t0=a*hop; seg=x[int(t0*SR):int((t0+L+X)*SR)].copy(); 
    pre=x[max(0,int(t0*SR)-SR):int(t0*SR)]; q=butter(2,hp,'high',fs=SR,output='sos'); seg=sosfilt(q,np.concatenate([pre,seg]),axis=0)[len(pre):]
    XN=X*SR; LN=len(seg)-XN; y=seg[:LN].copy(); r=np.linspace(0,np.pi/2,XN)[:,None]; y[:XN]=seg[:XN]*np.sin(r)+seg[LN:LN+XN]*np.cos(r)  # the end melts into the start
    y=y*10**((lu-synth.loud(np.concatenate([y]))[0])/20); y=synth.limit(y,.7)
    sf.write(f'out/amb_{k}.wav',y.astype(np.float32),SR); md=meta[b]
    info[k]=dict(id=b,title=md['title'],by=md['creator'],license=md['license'],start=round(t0),len=round(LN/SR,1))
    print(f"{k:11s} @{t0:.0f}s want{W:.2f} unwanted{U:.2f} peak+{pk:.0f}dB loud {synth.loud(y)} | {md['title'][-70:]}")
json.dump(info,open('out/amb.json','w'),ensure_ascii=False,indent=1)
