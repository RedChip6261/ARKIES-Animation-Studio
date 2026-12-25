"""Telugu text phoneme/viseme sequence, optional measured acoustic timing refinement.
No TTS, no external service. Boundaries estimated from text and waveform, NOT
linguistically verified forced alignment; the original audio spans remain exact.
"""
import json, math, pathlib, subprocess, unicodedata, bisect
from functools import lru_cache
VOWELS=dict(zip("అఆఇఈఉఊఋౠఎఏఐఒఓఔ",["a","aa","i","ii","u","uu","ri","rii","e","ee","ai","o","oo","au"]))
SIGNS=dict(zip("ాిీుూృౄెేైొోౌ",["aa","i","ii","u","uu","ri","rii","e","ee","ai","o","oo","au"]))
CONSONANTS={
'క':'k','ఖ':'kh','గ':'g','ఘ':'gh','ఙ':'ng',
'చ':'ch','ఛ':'chh','జ':'j','ఝ':'jh','ఞ':'ny',
'ట':'tt','ఠ':'tth','డ':'dd','ఢ':'ddh','ణ':'nn',
'త':'t','థ':'th','ద':'d','ధ':'dh','న':'n',
'ప':'p','ఫ':'ph','బ':'b','భ':'bh','మ':'m',
'య':'y','ర':'r','ల':'l','వ':'v','శ':'sh','ష':'ss','స':'s','హ':'h','ళ':'ll','ఱ':'rr'}
# jaw, round, wide, closure, tongue; lips closed for bilabial p/b/m.
MOUTH={
'a':(.78,0,.15,0,0),'aa':(.92,0,.19,0,0),'i':(.28,0,.88,0,0),'ii':(.32,0,.95,0,0),
'u':(.26,.90,0,0,0),'uu':(.30,1,0,0,0),'e':(.45,0,.7,0,0),'ee':(.43,0,.8,0,0),
'o':(.44,.73,0,0,0),'oo':(.40,.86,0,0,0),'ai':(.64,.05,.50,0,0),'au':(.65,.40,.12,0,0),
'ri':(.26,.05,.32,0,.65),'rii':(.28,.04,.38,0,.70),'pause':(0,0,0,1,0)}
for p in ('p','ph','b','bh','m'): MOUTH[p]=(.0,0,0,1,0)
for p in ('t','th','d','dh','n','tt','tth','dd','ddh','nn','l','ll','r','rr'): MOUTH[p]=(.23,.0,.16,0,.80)
for p in ('k','kh','g','gh','ng','ch','chh','j','jh','ny'): MOUTH[p]=(.30,.10,.18,0,.28)
for p in ('sh','ss','s'): MOUTH[p]=(.17,.09,.52,0,.3)
MOUTH.update(y=(.22,0,.63,0,.13),v=(.13,.34,.08,.40,.0),h=(.49,.05,.19,0,0))
def tokens(text):
    text=unicodedata.normalize('NFC',text)
    out=[];i=0
    while i<len(text):
        c=text[i];i+=1
        if c in VOWELS:out.append(VOWELS[c])
        elif c in CONSONANTS:
            out.append(CONSONANTS[c])
            if i<len(text) and text[i]=='్':i+=1
            elif i<len(text) and text[i] in SIGNS:
                out.append(SIGNS[text[i]]);i+=1
            else:out.append('a')
        elif c in 'ంఁ':
            next_c=next((x for x in text[i:] if x not in '\u200d\u200c '),'')
            out.append('m' if next_c in 'పఫబభమ' else 'ng' if next_c in 'కఖగఘ' else 'n')
        elif c=='ః':out.append('h')
        elif c in '.?!;:,।':out.append('pause')
        elif c.isspace():
            # word boundaries are not mandatory silences.
            pass
        elif c in '\u200d\u200c':pass
        else:raise ValueError('Unhandled Telugu character '+repr(c))
    return out
def weight(p):
    if p=='pause': return 1.3
    if p in ('aa','ii','uu','ee','oo','ai','au','rii'): return 1.58
    if p in VOWELS.values(): return 1.0
    if p=='m' or p=='n':return .75
    return .64
def smooth(t):t=min(1,max(0,t));return t*t*(3-2*t)
def windows(c,speech=None):
    """Nominal durations warped by monotonic local waveform salience.
    Boundary refinement searches ±35 ms for acoustic lows around closures and
    pauses; measured RMS never decides which phoneme/viseme is active."""
    a,b=c['start_seconds'],c['end_seconds']; p=tokens(c['text_te'])
    w=[weight(x) for x in p];total=sum(w);edges=[a]
    for i in range(1,len(p)):
        t=a+(b-a)*sum(w[:i])/total
        if speech and ('pause' in (p[i-1],p[i]) or p[i] in ('p','ph','b','bh','m')):
            # not allowed outside the adjacent nominal intervals
            hi=a+(b-a)*sum(w[:i+1])/total
            lo=edges[-1]+.015
            d=min(.035, max(0,(hi-t)*.33))
            cand=[min(hi-.015,max(lo,t+k*d/4)) for k in range(-4,5)]
            t=min(cand,key=lambda x:speech(x)+.05*abs(x-t)/.035)
        edges.append(max(edges[-1]+.001,min(b-.001*(len(p)-i),t)))
    edges.append(b)
    return p,edges
def style(cue,speaker,active):
    # Scene-specific actor direction: concern, protection, reassurance, gaze x/y.
    table={
'D01':(.62,0,.30,.24,-.12),'D02':(.52,0,0,-.30,-.27),
'D03':(.28,.56,.16,.10,-.38),'D04':(.37,0,0,-.12,-.37),
'D05':(.24,.77,.27,.28,-.08),'D06':(.55,0,0,-.27,.06),
'D07':(.62,0,0,.15,.12),'D08':(.55,0,0,.16,-.25),
'D09':(.77,.25,.13,-.16,-.16),'D10':(.63,.12,.40,.18,.10),
'D11':(.85,0,0,-.25,-.15),'D12':(.62,0,.08,-.30,.05),
'D13':(.79,0,0,-.24,.06),'D14':(.52,.25,.21,.10,-.14),
'D15':(.55,0,.10,0,-.18),'D16':(.26,0,.85,.24,.14),
'D17':(.18,0,.50,.10,-.28)}
    v=table[cue]
    scale=1 if active else .60
    # listening actor looks at speaker, not random sideways stares
    gaze=(v[3],v[4]) if active else ((-.22 if speaker=='కృష్ణ' else .22),-.04)
    return tuple(x*scale for x in v[:3])+gaze
class Performance:
    def __init__(self,timing_path, acoustic=True):
        path=pathlib.Path(timing_path); self.timing=json.loads(path.read_text())
        self.cues=self.timing['cues'];self.audio_used=False
        self.rms=None
        if acoustic:
            try:
                import numpy as np
                raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path.parent/self.timing['master_flac']),'-f','s16le','-'])
                a=np.frombuffer(raw,'<i2').astype(np.float32)
                assert len(a)==self.timing['master_samples']
                block=480
                rs=np.sqrt(np.mean(a[:len(a)//block*block].reshape(-1,block)**2,axis=1))
                ceiling=max(1,float(np.quantile(rs[rs>0],.90)))
                self.rms=rs/ceiling;self.audio_used=True
            except (OSError,ValueError,AssertionError,ImportError,subprocess.SubprocessError):
                pass
        self.windows=[windows(c,self.energy if self.audio_used else None) for c in self.cues]
    def energy(self,t):
        return float(self.rms[min(len(self.rms)-1,max(0,round(t*100)))])
    def at(self,seconds,speaker_te):
        t=float(seconds); mouth=(0,0,0,1,0); emo=(.12,0,.09,0,-.04)
        for j,c in enumerate(self.cues):
            a,b=c['start_seconds'],c['end_seconds']
            if a-.55<=t<=b+.55:
                act=c['speaker_te']==speaker_te
                g=smooth((t-(a-.55))/.55)*smooth(((b+.55)-t)/.55)
                e=style(c['cue'],speaker_te,act)
                emo=tuple(v*g for v in e)
                if act and a<=t<b:
                    p,edges=self.windows[j];i=min(len(p)-1,bisect.bisect_right(edges,t)-1)
                    dur=edges[i+1]-edges[i]
                    blend=min(.045,dur*.35)
                    cur=MOUTH[p[i]]
                    left=MOUTH[p[i-1]] if i else MOUTH['pause']
                    right=MOUTH[p[i+1]] if i<len(p)-1 else MOUTH['pause']
                    if t<edges[i]+blend:
                        q=.5+.5*smooth((t-edges[i])/blend)
                        mouth=tuple(x*q+y*(1-q) for x,y in zip(cur,left))
                    elif t>edges[i+1]-blend:
                        q=.5*smooth((edges[i+1]-t)/blend)+.5
                        mouth=tuple(x*q+y*(1-q) for x,y in zip(cur,right))
                    else:mouth=cur
                    # Keep posture from phoneme, only gently gate on observed energy.
                    if self.audio_used:
                        silence=1-smooth(self.energy(t)/.045)
                        mouth=tuple(x*(1-silence)+y*silence for x,y in zip(mouth,MOUTH['pause']))
                break
        # hand-directed irregular blinks, brief and non-periodic; suppress
        # blinking during an emotional reveal except natural short closures.
        times=(1.8,10.8,17.2,23.6,32.4,40.9,49.3,57.9,65.3,75.9,82.1,89.8,98.4,107.7,115.4,124.1,133.0,140.5,146.2)
        shift=.57 if speaker_te=='కృష్ణ' else 0
        blink=max((1-smooth(abs(t-(z+shift))/.105) for z in times),default=0)
        keys=('jaw','round','wide','close','tongue','blink','concern','warning','warmth','gaze_x','gaze_y')
        return dict(zip(keys,(*mouth,blink,*emo)))

# Blender hook; keep pure evaluator importable without bpy.
BLENDER_KEYS = {
    'Measured jaw opening':'jaw','Rounded vowel mouth':'round',
    'Wide vowel mouth':'wide','Natural eyelid blink':'blink',
    'Worried quiet expression':'concern','Protective warning expression':'warning',
    'Warm reassurance expression':'warmth','Bilabial lip closure':'close',
    'Tongue/dental mouth':'tongue','Eye gaze horizontal':'gaze_x','Eye gaze vertical':'gaze_y',
}
def apply_actor_keys(body,weights,frame):
    """Apply to actual named morphs if present, with explicit closed labials.
    Compatible with baseline closed-mouth rest geometry. For missing optional
    keys no fictional morph is claimed; jaw/round/wide still close correctly.
    """
    keys=body.data.shape_keys.key_blocks
    for name,field in BLENDER_KEYS.items():
        key=keys.get(name)
        if key is None:continue
        value=weights[field]
        if field in ('jaw','round','wide'):
            value*=1-weights['close']
        # signed gaze only for keys that have signed slider range.
        key.value=max(key.slider_min,min(key.slider_max,value))
        key.keyframe_insert('value',frame=frame)
