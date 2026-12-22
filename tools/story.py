#!/usr/bin/env python3
"""Offline story import, timing conversion, continuity inspection and cue export."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / 'story'
ORIGINAL = STORY / 'original'
IDS = {
    'కృష్ణ':'krishna', 'శివ':'shiva', 'తాత':'tata', 'తాత రుద్రయ్య':'tata',
    'ఇల':'ila', 'కార్తీక్':'karthik', 'కాలనేమి':'kalanemi', 'విశాఖ':'vishakha',
    'అమ్మమ్మ':'lakshmi', 'దేవదత్త':'devadatta', 'ద్రోణవర్మ':'dronavarma',
    'చిన్ని':'chinni', 'కృష్ణ దూర స్వరం':'krishna', 'అమ్మమ్మ జ్ఞాపకం':'lakshmi',
    'కథకుడు':'narrator', 'గురువు':'guru', 'బాలుడు':'boy',
    'గ్రామస్థుడు':'villager', 'దూత':'messenger', 'చిన్నారి':'child',
    'ప్రతిధ్వని':'echo', 'కాపలాదారుడు':'guard', 'ప్రతినిధి':'delegate',
    'ప్రకటకుడు':'announcer', 'లేఖకుడు':'scribe', 'చెల్లి':'sister', 'రాజు':'king',
    'వాయు గురువు':'wind_master', 'సేవకుడు':'attendant', 'వైద్యుడు':'healer',
    'వృద్ధుడు':'elder', 'పోటీదారుడు':'competitor', 'విద్యార్థి':'student',
    'ప్రయాణికుడు':'traveller','పడవవాడు':'boatman','రహస్య స్వరం':'secret_voice',
    'స్వరం':'voice','మాయా స్వరం':'illusion_voice','కార్తీక్ అనుచరుడు':'karthik_follower',
    'తల్లి':'mother','ద్వారపాలకుడు':'gatekeeper','గూఢచారి':'spy','కాపలా స్వరం':'guard_voice',
}
def check(condition, detail):
    if not condition:
        raise ValueError(detail)

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def dump(data, compact=False):
    return json.dumps(data, ensure_ascii=False, indent=None if compact else 2,
                      separators=(',',':') if compact else None)+'\n'

def save(path, data, compact=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(dump(data,compact),encoding='utf-8')

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def source_path(n):
    return ORIGINAL/f'episode_{n:03d}.json'

def timing(f, fps=48, source=30):
    """Nearest integer at each absolute boundary. No accumulation of rounded durations."""
    return (2*f*fps + source)//(2*source)

def normalized(ep, fps=48):
    check(ep['fps']==30 and ep['duration_frames']==4500 and ep['duration_seconds']==150, 'Unknown timebase')
    eid = f"E{ep['number']:03d}"
    def interval(cue):
        return {'start':timing(cue['start_frame'],fps),'end':timing(cue['end_frame'],fps)}
    result = {'id':eid, **{k:ep[k] for k in ['number','title','title_te','arc','arc_title','continuity']},
              'fps':fps, 'duration':150, 'frames':timing(4500,fps),
              'source':f"story/original/episode_{ep['number']:03d}.json", 'scenes':[]}
    for s in ep['scenes']:
        scene={'id':f"{eid}_S{s['scene']}",'scene':s['scene'],'location':s['location'],**interval(s),
               'audio_palette':s['audio_palette'],'shots':[]}
        for q in s['shots']:
            block={k:q[k] for k in ('id','beat','action','camera','audio')}
            block.update(interval(q))
            if 'onscreen_title' in q:
                title=q['onscreen_title']
                block['onscreen_title']={'text':title['text'],'overlay':title['overlay'],**interval(title)}
            block['dialogue']=[
                {'id':f"{q['id']}_D{i}",'characterId':IDS[d['speaker_te']],
                 'speaker_te':d['speaker_te'],'text_te':d['text_te'],**interval(d)}
                for i,d in enumerate(q['dialogue'],1)]
            scene['shots'].append(block)
        result['scenes'].append(scene)
    return result

def validate(ep):
    """Check all 3/9/line intervals and title validity in one timebase."""
    eid = ep['id']
    check(ep['frames']==ep['fps']*150 and len(ep['scenes'])==3, eid)
    s0=0
    for i,s in enumerate(ep['scenes'],1):
        check(s['id']==f'{eid}_S{i}' and s['start']==s0 and s['end']==ep['fps']*50*i, s['id'])
        check(len(s['shots'])==3,s['id'])
        q0=s0
        for j,q in enumerate(s['shots'],1):
            check(q['id']==f"{s['id']}_B{j}" and q0==q['start']<q['end']<=s['end'],q['id'])
            q0=q['end']
            d0=q['start']
            for k,d in enumerate(q['dialogue'],1):
                check(d['id']==f"{q['id']}_D{k}" and d0<=d['start']<d['end']<=q0,d['id'])
                check(d['characterId']==IDS[d['speaker_te']] and d['text_te'].strip(),d['id'])
                d0=d['end']
            check(('onscreen_title' in q)==(i==j==1), q['id']+' title')
            if 'onscreen_title' in q:
                t=q['onscreen_title']
                check(q['start']<=t['start']<t['end']<=q0 and t['text'],q['id']+' title')
        check(q0==s['end'],s['id'])
        s0=s['end']
    check(s0==ep['frames'],eid)

def archive(path):
    """Read only expected members and verify the 108 scripts against the consolidated export."""
    with ZipFile(path) as z:
        root=[n for n in z.namelist() if n.endswith('.json') and '/' not in n]
        check(len(root)==1,'Expected exactly one aggregate JSON')
        master=json.loads(z.read(root[0]))
        check(len(master['episodes'])==108,'Expected 108 episodes')
        entries={}
        for n,ep in enumerate(master['episodes'],1):
            p=source_path(n)
            raw=z.read('episodes/'+p.name)
            doc=json.loads(raw)
            check(doc['episode']==ep and ep['number']==n and doc['format']==master['metadata']['format'],p.name)
            for rate in (24,30,48):
                validate(normalized(ep,rate))
            entries[p]=raw
        return master['metadata'], entries

def import_original(path):
    meta,entries=archive(path)
    ORIGINAL.mkdir(parents=True,exist_ok=True)
    for p,raw in entries.items():
        check(not p.exists() or p.read_bytes()==raw, f'Existing different source at {p}. Import in a fresh directory.')
    for p,raw in entries.items():
        if not p.exists():
            p.write_bytes(raw)
    save(STORY/'source.json', {'archive':path.name,'sha256':digest(path.read_bytes()),'metadata':meta,
                              'files':{p.name:digest(raw) for p,raw in entries.items()}})

def episodes(fps=48):
    source=read(STORY/'source.json')
    items=[]
    for n in range(1,109):
        p=source_path(n)
        raw=p.read_bytes()
        check(digest(raw)==source['files'][p.name],'Source hash mismatch: '+p.name)
        ep=normalized(json.loads(raw)['episode'],fps)
        check(ep['number']==n, p.name)
        validate(ep)
        items.append(ep)
    return items

def index(items):
    return {'series':'Adrishya Agni • అదృశ్య అగ్ని','source':'story/source.json',
            'timing':'30 fps originals. Browser uses 48 fps with global end-exclusive boundaries. Dialogue timing is provisional.',
            'render':{'width':1080,'height':1920,'fps':48,'alternativeFps':24,'audioHz':48000,'channels':2,'video':'h264','audio':'aac'},
            'episodes':[{**{k:ep[k] for k in ('id','number','title','title_te','arc','arc_title','duration','frames','fps','source','continuity')},
                         'locations':[s['location'] for s in ep['scenes']],
                         'lines':sum(len(q['dialogue']) for s in ep['scenes'] for q in s['shots'])} for ep in items]}

def subtitles(ep, vtt=False):
    def stamp(frame):
        t=timing(frame,1000,ep['fps'])
        h,t=divmod(t,3600000)
        m,t=divmod(t,60000)
        s,t=divmod(t,1000)
        sep='.' if vtt else ','
        return f'{h:02d}:{m:02d}:{s:02d}{sep}{t:03d}'
    cues=[d for s in ep['scenes'] for q in s['shots'] for d in q['dialogue']]
    return ('WEBVTT\n\n' if vtt else '')+'\n\n'.join(
        f"{i}\n{stamp(d['start'])} --> {stamp(d['end'])}\n{d['text_te']}" for i,d in enumerate(cues,1))+'\n'

def audit():
    items=episodes()
    check(items==read(STORY/'episodes.json'),'Browser data differs from master')
    check(index(items)==read(ROOT/'EPISODE_INDEX.json'),'Index differs from master')
    for rate in (24,30):
        episodes(rate)
    cast=read(ROOT/'CHARACTER_BIBLE.json')
    check(cast['speakerMap']==IDS,'Speaker map changed')
    ids={c['id'] for c in cast['characters']}
    check(len(ids)==len(cast['characters']) and ids>=set(IDS.values()),'Cast bindings')
    check(len(read(ROOT/'WORLD_BIBLE.json')['episodeLocations'])==324,'Location count')
    shots={q['id']:q for e in items for s in e['scenes'] for q in s['shots']}
    n=sum(len(q['dialogue']) for q in shots.values())
    check(len(shots)==972 and n==1496,'Schedule count')
    for name,h in read(STORY/'sources'/'references.json')['files'].items():
        check(digest((STORY/'sources'/name).read_bytes())==h,'Changed reference '+name)
    staging=read(STORY/'E001_staging.json')['shots']
    check([s['shot'] for s in staging]==list(shots)[:9],'E001 staging')
    for s in staging:
        on=set(s['allowed'])
        check(on<=ids and not on.intersection({'karthik','kalanemi','chinni','narrator'}),'E001 cast')
        check({d['characterId'] for d in shots[s['shot']]['dialogue']} <= on|set(s['voiceOnly']),s['shot'])
    events=read(STORY/'continuity.json')['events']
    check(all(x['shot'] in shots for x in events),'Unresolved continuity reference')
    check([x['shot'] for x in events]==sorted(x['shot'] for x in events),'Unordered continuity reference')
    return {'scope':'Data integrity, cue ranges, source checksums, role IDs and editorial references. Voice sync and images require separate production QA.',
            'episodes':len(items),'scenes':324,'shotBlocks':len(shots),'dialogueLines':n,'speakerLabels':len(IDS),
            'durationSeconds':sum(e['duration'] for e in items),'fpsChecked':[24,30,48],
            'continuityEvents':len(events),'E001StagingBlocks':len(staging),'originalEpisodesHashChecked':108}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--archive',type=Path,help='Import original production ZIP and compare the individual scripts to its master')
    a.add_argument('--rebuild',action='store_true',help='Rewrite the browser episode array and index from the preserved scripts')
    a.add_argument('--subtitles',type=Path,help='Generate SRT and WebVTT files in a directory')
    a.add_argument('--fps',type=int,choices=[24,30,48],default=48)
    a.add_argument('--episode',type=int,choices=range(1,109),metavar='1..108')
    a.add_argument('--state',help='Last observed continuity markers through a shot ID such as E064_S1_B3')
    args=a.parse_args()
    if args.archive:
        import_original(args.archive)
    if args.rebuild or args.archive:
        items=episodes()
        save(STORY/'episodes.json',items,True)
        save(ROOT/'EPISODE_INDEX.json',index(items))
    report=audit()
    if args.subtitles:
        args.subtitles.mkdir(parents=True,exist_ok=True)
        for ep in episodes(args.fps):
            if args.episode and ep['number']!=args.episode:
                continue
            for ext in ['srt','vtt']:
                (args.subtitles/(ep['id']+'.'+ext)).write_text(subtitles(ep,ext=='vtt'),encoding='utf-8')
    if args.state:
        check(args.state in {q['id'] for e in episodes() for s in e['scenes'] for q in s['shots']},'Unknown shot')
        print(dump({x['key']:x for x in read(STORY/'continuity.json')['events'] if x['shot']<=args.state}))
    else:
        print(dump(report),end='')
