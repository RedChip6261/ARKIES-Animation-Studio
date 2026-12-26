"""Exact user dialogue placement at canonical 30fps source cue sample positions.
D03 intentionally silent pending right-wrist corrected Kore voice. No added music."""
import pathlib,wave,hashlib,json,numpy as np
P=pathlib.Path(__file__).resolve().parent
source=P.parent/'motion/conversation_native'
canon=json.loads((P.parent/'benchmark_e002/episode_002_canonical.json').read_text())
clips=[]
for shot in canon['episode']['scenes'][0]['shots']:
 for d in shot['dialogue']:clips.append(d)
assert len(clips)==6
out=np.zeros(50*48000,dtype='<i2');rows=[]
for i,c in enumerate(clips,1):
 a=c['start_frame']*1600; planned=c['end_frame']*1600
 if i==3:
  rows.append({'cue':'D03','start_sample':a,'planned_end_sample':planned,'status':'BLOCKED: source says left, approved wrist right; wait for user-provided corrected Gemini Kore audio','text_required':'కుడి చెయ్యి ఇవ్వు బిడ్డా. ముడి సడలకూడదు.'});continue
 f=(source if i<3 else P)/f'E002_D0{i}.wav'
 with wave.open(str(f),'rb') as w:
  assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,48000)
  b=np.frombuffer(w.readframes(w.getnframes()),'<i2')
 assert not np.any(out[a:a+len(b)]),('cue overlap',i)
 out[a:a+len(b)]=b
 raw=f.read_bytes()
 rows.append({'cue':f'D0{i}','start_sample':a,'end_sample':a+len(b),'planned_end_sample':planned,'bytes':len(raw),'samples':len(b),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'text':c['text_te'],'status':'EXACT USER PCM; NO TIME STRETCH'})
p=P/'E002_S1_50s_Dialogue_Only_D03_BLOCKED.wav'
with wave.open(str(p),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(out.tobytes())
with wave.open(str(p),'rb') as w:
 q=np.frombuffer(w.readframes(w.getnframes()),'<i2')
 assert np.array_equal(q,out)
for row in rows:
 if 'end_sample' in row:
  f=(source if int(row['cue'][-1])<3 else P)/f'E002_{row["cue"]}.wav'
  with wave.open(str(f),'rb') as w:assert q[row['start_sample']:row['end_sample']].tobytes()==w.readframes(w.getnframes())
(P/'scene1_exact_audio_manifest.json').write_text(json.dumps({'duration_samples':len(out),'sample_rate':48000,'pcm_sha256':hashlib.sha256(out.tobytes()).hexdigest(),'cues':rows},indent=2,ensure_ascii=False))
print('EXACT_AUDIO',len(out),[(r['cue'],r.get('samples'),r['start_sample'])for r in rows],flush=True)
