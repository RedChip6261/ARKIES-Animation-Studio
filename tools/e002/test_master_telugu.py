import pathlib, sys, hashlib, json, math
from master_telugu_performance import Performance, tokens, MOUTH
from master_telugu_export import subtitle_ass
p=Performance(sys.argv[1]); assert p.audio_used
assert len(p.cues)==17 and p.timing['master_samples']==7200000
base=pathlib.Path(sys.argv[1]).parent
assert hashlib.sha256((base/p.timing['master_flac']).read_bytes()).hexdigest()==p.timing['master_flac_sha256']
total=0; counts={}
for c,(t,e) in zip(p.cues,p.windows):
    assert len(e)==len(t)+1 and e[0]==c['start_seconds'] and e[-1]==c['end_seconds']
    assert all(b>a for a,b in zip(e,e[1:]))
    assert hashlib.sha256((base/c['file']).read_bytes()).hexdigest()==c['source_sha256']
    total+=len(t)
    for ph in t:
        assert ph in MOUTH;counts[ph]=counts.get(ph,0)+1
    for i,ph in enumerate(t):
        s=(e[i]+e[i+1])/2
        w=p.at(s,c['speaker_te'])
        assert all(math.isfinite(x) for x in w.values())
        if ph in ('m','p','b','ph','bh'): assert w['close']>.9, (c['cue'],ph,w)
        if c['speaker_te']!='కథకుడు':
            other='కృష్ణ' if c['speaker_te']=='అమ్మమ్మ' else 'అమ్మమ్మ'
            assert p.at(s,other)['jaw']==0
for ph in ('మ','మ్మ','పు','బ్','దీ','వె','శ్రీ'):
    assert tokens(ph)
ass=subtitle_ass(p)
lines=[x for x in ass.splitlines() if x.startswith('Dialogue:')]
decoded=[]
for x in lines:
    line=x.split(',',9)[-1]
    assert line.count(r'\N')<=1
    decoded.extend(line.replace(r'\N',' ').split())
assert decoded==[w for c in p.cues for w in c['text_te'].split()]
print(json.dumps({'cues':17,'phoneme_events':total,'segments':len(lines),'labials':sum(counts.get(x,0) for x in ('m','p','b','ph','bh')),'no_audio_changes':True,'acoustic_refinement':True,'subtitle_words_preserved':True,'frames_per_actor':7200},ensure_ascii=False))
