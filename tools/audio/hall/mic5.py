from lib import *; import json,sys,shutil,glob; from script3 import lines; from mic2 import mic
P=json.load(open(sys.argv[1])); CT=sys.argv[2]; B=json.loads(sys.argv[3]); R=sys.argv[4].rstrip('/')+'/'  # the checkout
HB=tuple(k for k,r,*_ in lines() if r=='B'); J={}
def put(k,f,e,soft): a=trim(sf.read(f)[0],.012,pad=.06); out('v/'+k,fade(mic(a,.25 if soft else e),.01,.06),-18.5+2.2*e,64)
for k,r,t,e,g,new in lines(): put(k,P[k] if new else f'v2/{k}.wav',e,r=='A'); J[k]=dict(who=r,text=t,heat=e,gap=g)
c=sf.read(CT)[0]; B=B+[len(c)/24000]; on=[]
for i in range(10):
  s=trim(c[int(B[i]*24000):int(B[i+1]*24000)],.06,pad=.03); en=np.convolve(np.abs(s),np.ones(480)/480,'same'); on.append(round(float(np.argmax(en>.45*en.max())/24000),3)); out(f'v/n{10-i}',fade(mic(s,.25),.008,.05),-16.5,64)
o=0;b=b'';I={}
for f in sorted(glob.glob('web/a/v/*.mp3')): d=open(f,'rb').read(); I[os.path.basename(f)[:-4]]=[o,len(d)]; o+=len(d); b+=d
open(R+'audio/hall/voices.mp3','wb').write(b)
open(R+'js/hall-sound/commentary.js','w').write('''// The Hour record's two commentators: Dana (A) calls it, Hugh (B) used to ride it. Computer-made voices (audio/hall/SOURCES.md).
// To remove them for good, delete this file and audio/hall/voices.mp3, then run npm run routes:build: the hall goes on without them. [hour sound, 30 Dec 2026]
//
//   SCRIPT   { name: { who, text, heat 0-1, gap } }   gap: seconds after the line before it; below zero they cut in
//   COUNT    where the beat falls inside each spoken number, ten to one (seconds)
//   line(name, base) → a promise of that line's mp3, cut from the one file; fetchVoices(base) fetches it ahead
export const SCRIPT = {
'''+''.join(f"  {json.dumps(k)}: {{ who: '{v['who']}', heat: {v['heat']}, gap: {v['gap']}, text: {json.dumps(v['text'])} }},\n" for k,v in J.items())+'''};
export const COUNT = '''+json.dumps(on)+''';
// [from, length] in bytes
const PACK = '''+json.dumps(I,separators=(',',':'))+''';
export const LINES = Object.keys(PACK);

let file = null;
export function fetchVoices(base) {
  file ||= fetch(new URL('voices.mp3', base)).then((r) => { if (!r.ok) throw new Error(`voices: ${r.status}`); return r.arrayBuffer(); }).catch((err) => { file = null; throw err; });
  return file;
}
export async function line(name, base) { const [from, n] = PACK[name]; return (await fetchVoices(base)).slice(from, from + n); }
'''); print(len(I),len(b),on)
