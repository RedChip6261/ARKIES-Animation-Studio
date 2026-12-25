"""Export compact actor performance timeline and shaped ASS subtitles.
Run Python from repository tree; pass locked verified_timing.json.
"""
import argparse, json, pathlib, unicodedata
from master_telugu_performance import Performance
ACTORS=('కృష్ణ','అమ్మమ్మ')
FIELDS=('jaw','round','wide','close','tongue','blink','concern','warning','warmth','gaze_x','gaze_y')
def length(word):
    return sum(1 for c in word if not unicodedata.category(c).startswith('M'))
def balanced_lines(text):
    words=text.split()
    if length(text)<=26:return text
    best=min(range(1,len(words)),key=lambda i: abs(length(' '.join(words[:i]))-length(' '.join(words[i:]))))
    return ' '.join(words[:best]) + r'\N' + ' '.join(words[best:])
def stamp(x):
    cs=round(x*100);h=cs//360000;m=cs//6000%60;s=cs//100%60
    return f'{h}:{m:02d}:{s:02d}.{cs%100:02d}'
def subtitle_ass(p):
    header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Film,Noto Sans Telugu,51,&H00F5F3EA,&H000000FF,&H00161920,&H50000000,0,0,0,0,100,100,0,0,1,2.8,0.6,2,94,94,296,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines=[]
    for c in p.cues:
        a,b=c['start_seconds'],c['end_seconds']
        words=c['text_te'].split()
        # 2 lines max, split only the longest phrases into paced chunks.
        if length(c['text_te'])<=48:
            chunks=[c['text_te']]
        else:
            chunks=[];current=[]
            for w in words:
                if current and length(' '.join(current+[w]))>42:
                    chunks.append(' '.join(current));current=[]
                current.append(w)
            if current:chunks.append(' '.join(current))
        weights=[max(1,length(x)) for x in chunks];t=a
        for i,(chunk,w) in enumerate(zip(chunks,weights)):
            end=b if i==len(chunks)-1 else t+(b-a)*w/sum(weights)
            lines.append('Dialogue: 0,'+stamp(t)+','+stamp(end)+',Film,,0,0,0,,'+balanced_lines(chunk))
            t=end
    return header+'\n'.join(lines)+'\n'
def export(p,out):
    out.mkdir(parents=True,exist_ok=True)
    # 48 Hz absolute scene clock matches existing engine: compact integers in
    # [-1000,1000], explicit fields/scale; no per-frame repeated JSON keys.
    frames={a:[[round(v[k]*1000) for k in FIELDS] for v in (p.at(i/48,a) for i in range(7200))] for a in ACTORS}
    timeline=json.dumps({'hz':48,'scale':1000,'fields':FIELDS,'actors':frames,'alignment':'text phonemes with optional RMS-informed boundary refinement (not forced alignment)','acoustic_used':p.audio_used},ensure_ascii=False,separators=(',',':'))
    (out/'master_telugu_timeline.json').write_text(timeline)
    (out/'master_telugu_timeline.mjs').write_text('const T='+timeline+';\nexport function teluguPerformance(frame48,actorId){const id=actorId==="krishna"?"కృష్ణ":"అమ్మమ్మ";const i=Math.min(7199,Math.max(0,Math.round(frame48)));return Object.fromEntries(T.fields.map((k,j)=>[k,T.actors[id][i][j]/T.scale]));}\n')
    (out/'master_telugu.te.ass').write_text(subtitle_ass(p))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('timing');ap.add_argument('output',type=pathlib.Path);ap.add_argument('--no-acoustic',action='store_true');args=ap.parse_args()
    p=Performance(args.timing,not args.no_acoustic);export(p,args.output)
