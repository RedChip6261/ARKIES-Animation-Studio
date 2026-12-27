import numpy as np, json, wave, hashlib,glob,textwrap
from pathlib import Path
def rd(file):
 with wave.open(file) as f:
  assert f.getparams()[:3]==(1,2,48000)
  return np.frombuffer(f.readframes(f.getnframes()),'<i2')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def make():
 cues=json.load(open('assets/verified_timing.json'))['cues']
 first=json.load(open('../input/scene1_exact_audio_manifest.json'))['cues']
 x=np.zeros(7200000,np.int16)
 for s in [1,2]:x[2400000*(s-1):2400000*s]=rd(glob.glob('assets/E002_S%d*wav'%s)[0])
 assert not np.any(x[939200:1148800])
 def time(s):
  t=int(round(s/48));return f'{t//3600000:02}:{(t//60000)%60:02}:{t//1000%60:02},{t%1000:03}'
 out=[];caps=[];v=np.zeros((3600,2),np.float32)
 for i,c in enumerate(cues,1):
  if i==3:continue
  a,b=(first[i-1] if i<=6 else c)['start_sample'],(first[i-1] if i<=6 else c)['end_sample']
  if i>=12:
   p='assets/'+c['file'].split('/')[-1];assert sha(p)==c['source_sha256']
   u=rd(p);assert len(u)==b-a;x[a:b]=u
  assert np.max(np.abs(x[a:b].astype(int)))>80
  t=c['text_te'];cuts=[j for j,z in enumerate(t) if z==' '];groups=[t]
  if len(t)>25:
   j=min(cuts,key=lambda j:abs(j-len(t)*.5))
   groups=[t[:j],t[j+1:]]
  caps.append(f'{len(caps)+1}\n{time(a)} --> {time(b)}\n'+'\n'.join(groups)+'\n\n')
  out.append({'cue':i,'start':a,'end':b,'voice':c['voice'],'line':t,'pcm':hashlib.sha256(x[a:b].tobytes()).hexdigest()})
  if i not in (15,17):
   for f in range(a//2000,b//2000+1):
    y=x[f*2000:f*2000+2000].astype(float)
    v[f,int(i in (1,5,9,10,14,16))]=np.clip((np.sqrt(np.mean(y*y))/2800)**.72,0,1)
 with wave.open('build/speech.wav','wb')as f:
  f.setparams((1,2,48000,0,'NONE',''));f.writeframes(x.tobytes())
 assert np.array_equal(rd('build/speech.wav'),x)
 Path('build/E002.te.srt').write_text(''.join(caps))
 np.save('assets/voice.npy',v)
 Path('qa/voices.json').write_text(json.dumps(out,indent=1,ensure_ascii=False))
 print('dialogue',len(out),len(x),sha('build/speech.wav'))
if __name__=='__main__':make()
