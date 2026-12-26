"""Prepare exact original D01 and D02 dialogue excerpt, with manually aligned Telugu phoneme targets.
No synthesis or waveform alteration: original PCM copied at sample-accurate canonical offsets.
Alignment is a hand-annotated diagnostic, not machine forced alignment."""
import numpy as np, wave, json, hashlib, pathlib
from scipy.signal import find_peaks
P=pathlib.Path(__file__).resolve().parent
RATE=48000; FPS=24; START=1.5; N=216; TOTAL=N*RATE//FPS
cues=[
 dict(id='D01',actor='elder',voice='Kore',text='ఈరోజు నీ ముఖంలో సూర్యుడు లేడే బిడ్డా.',start_sample=107184,expected='103d3bd9f4cffece356059dcc5832b483df20887decd689acf25aae0d98c653a',syllables=[
 ('ī','I','none',.08),('rō','O','dental',.26),('ju','U','dental',.56),('nī','I','dental',.84),
 ('mu','U','labial',1.065),('khaṃ','A','velar',1.30),('lō','O','dental',1.49),
 ('sū','U','dental',2.03),('ryu','U','dental',2.14),('ḍu','U','dental',2.35),
 ('lē','E','dental',2.46),('ḍē','E','dental',2.59),('bi','I','labial',2.77),('ḍḍā','A','dental',3.20)]),
 dict(id='D02',actor='hero',voice='Puck',text='నీకు చెప్పడానికి గెలుపు ఏమీ లేదు అమ్మమ్మా.',start_sample=332784,expected='79517efe0d567ecc5e9b647724710321b8343a1929a52a2dafa501e509b676d6',syllables=[
 ('nī','I','dental',.055),('ku','U','velar',.22),('che','E','dental',.31),('ppa','A','labial',.46),
 ('ḍā','A','dental',.62),('ni','I','dental',.72),('ki','I','velar',.82),('ge','E','velar',.94),
 ('lu','U','dental',1.09),('pu','U','labial',1.21),('ē','E','none',1.32),('mī','I','labial',1.48),
 ('lē','E','dental',1.61),('du','U','dental',1.77),('am','A','none',1.94),('ma','A','labial',2.10),('mmā','A','labial',2.31)])]
# jaw, round, wide, closed, tongue/dental
V={'A':[.80,.04,.10,0,.03],'O':[.58,.64,0,0,.02],'U':[.34,.82,0,0,.03],
   'I':[.24,0,.72,0,.04],'E':[.42,0,.60,0,.08]}
C={'labial':[.01,.10,.02,.97,0],'dental':[.15,.02,.23,.05,.72],
   'velar':[.19,.13,.12,.06,.08],'none':[.18,.09,.11,0,.03]}
mix=np.zeros(TOTAL,dtype=np.int16); rows=[]; audit=[]
for cue in cues:
 raw=(P/f'E002_{cue["id"]}.wav').read_bytes(); assert hashlib.sha256(raw).hexdigest()==cue['expected']
 with wave.open(str(P/f'E002_{cue["id"]}.wav'),'rb') as w:
  assert (w.getframerate(),w.getnchannels(),w.getsampwidth())==(RATE,1,2)
  pcm=np.frombuffer(w.readframes(w.getnframes()),np.int16).copy()
 off=cue['start_sample']-int(START*RATE); assert off>=0 and off+len(pcm)<=TOTAL
 assert not np.any(mix[off:off+len(pcm)]);mix[off:off+len(pcm)]=pcm
 t=np.arange(N)/FPS; dur=len(pcm)/RATE; cue['start_review_s']=off/RATE;cue['end_review_s']=(off+len(pcm))/RATE
 # Each explicitly named Telugu vowel receives a distinct shape; anticipatory consonant shape is placed
 # before every vowel. Longer silences in D01 are explicit release-to-rest holds.
 anchors=[(0.,np.zeros(5),'silence')]; syll=cue['syllables']
 for j,(unit,v,con,center) in enumerate(syll):
  prev=syll[j-1][3] if j else 0; nxt=syll[j+1][3] if j+1<len(syll) else dur
  onset=max(0.,center-min(.10,max(.025,(center-prev)*.52)))
  if j and center-prev>.30:
   anchors.append((prev+.12,np.zeros(5),'pause'))
   anchors.append((max(prev+.13,onset-.035),np.zeros(5),'pause'))
  if con!='none':anchors.append((onset,np.array(C[con]),con))
  vv=np.array(V[v]); anchors.append((center,vv,unit))
  if nxt-center>.20:anchors.append((min(nxt-.06,center+.075),vv*.83,unit+' carry'))
 anchors.append((dur,np.zeros(5),'end-rest'))
 anchors.sort(key=lambda x:x[0]); # merge equal timestamps conservatively
 uq=[]
 for a in anchors:
  if uq and a[0]<=uq[-1][0]+.001: uq[-1]=a
  else:uq.append(a)
 # smooth interpolation in between labelled targets, not RMS-driven.
 for i,ts in enumerate(t):
  local=ts-cue['start_review_s']
  if local<0 or local>dur:continue
  k=max(0,min(len(uq)-2,np.searchsorted([x[0] for x in uq],local)-1))
  x,a,_=uq[k]; y,b,_=uq[k+1]; u=np.clip((local-x)/max(.001,y-x),0,1);u=u*u*(3-2*u)
  p=a*(1-u)+b*u
  # low-amplitude / breath gate is only a restrained 12% jaw correction, never the viseme selection.
  ss=int(local*RATE);r=pcm[max(0,ss-480):min(len(pcm),ss+480)].astype(float)/32768
  rms=float(np.sqrt(np.mean(r*r))) if len(r) else 0
  p[0]*=.88+.12*min(1,rms/.065)
  rows.append(dict(frame=i+1,actor=cue['actor'],time=round(ts,6),cue=cue['id'],values=p.round(6).tolist()))
 cue['anchors']=[dict(t=round(x,5),values=np.round(a,5).tolist(),label=l) for x,a,l in uq]
 audit.append(dict(cue=cue['id'],original_pcm_sha256=hashlib.sha256(pcm.tobytes()).hexdigest(),review_pcm_sha256=hashlib.sha256(mix[off:off+len(pcm)].tobytes()).hexdigest(),start_sample=off,end_sample=off+len(pcm),samples=len(pcm)))
with wave.open(str(P/'Conversation_D01_D02_Original_PCM.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(mix.tobytes())
def tc(s):
 ms=round(s*1000);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);z,ms=divmod(ms,1000)
 return f'{h:02d}:{m:02d}:{z:02d},{ms:03d}'
lines=['ఈరోజు నీ ముఖంలో\nసూర్యుడు లేడే బిడ్డా.','నీకు చెప్పడానికి గెలుపు\nఏమీ లేదు అమ్మమ్మా.']
(P/'Conversation_D01_D02.te.srt').write_text('\n\n'.join(f"{i+1}\n{tc(c['start_review_s'])} --> {tc(c['end_review_s'])}\n{lines[i]}" for i,c in enumerate(cues))+'\n',encoding='utf-8')
(P/'conversation_visemes.json').write_text(json.dumps(dict(fps=FPS,frames=N,source_start_s=START,duration_s=N/FPS,alignment='manual Telugu syllable/viseme annotation using acoustic peak and pause measurements; not forced-aligned',cues=cues,frames_data=rows,audio_exact=audit),ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(audit,indent=2))
