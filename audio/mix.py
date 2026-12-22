#!/usr/bin/env python3
"""Offline ARKIES Telugu track and caption export. Only FFmpeg and C++17 required."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parent
KINDS = 'step swish impact strike bell pluck heartbeat spark thunder water cloth hum'.split()
FIELDS = ('characterId', 'start', 'end', 'text_te')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def checked_int(n, lo, hi, key):
    if type(n) is not int or not lo <= n <= hi:
        raise ValueError(f'{key} must be an integer in [{lo}, {hi}], got {n!r}')
    return n


def unpack(data, code):
    """Return an edited studio episode or one normalized series entry."""
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,48}', code):
        raise ValueError('Invalid episode ID')
    if isinstance(data, dict) and 'episodes' in data:
        data = data['episodes']
    if isinstance(data, list):
        matches = [e for e in data if e.get('id') == code]
        if len(matches) != 1:
            raise ValueError(f'Expected one {code} in this script')
        data = matches[0]
    if not isinstance(data, dict) or data.get('id', code) != code:
        raise ValueError(f'Expected normalized {code} script')
    if data.get('fps', 48) != 48:
        raise ValueError('Use 48 Hz editing data, even for a 24 fps export')
    frames = checked_int(data.get('frames'), 1, 28800, 'frames')
    shots = data.get('shots', [q for s in data.get('scenes', []) for q in s['shots']])
    dialogue = data.get('dialogue', [d for q in shots for d in q.get('dialogue', [])])
    last = 0
    for d in dialogue:
        a = checked_int(d['start'], last, frames-1, 'ordered non-overlapping line start')
        last = checked_int(d['end'], a+1, frames, 'line end')
        if not all(isinstance(d.get(k), str) for k in ('text_te', 'characterId')):
            raise ValueError('Each line requires a characterId and text_te')
    return data, dialogue, shots, frames


def signature(dialogue):
    return [[d[k] for k in FIELDS] for d in dialogue]


def find_master(voices, code, frames, dialogue):
    movie, info = voices / (code+'.m4a'), voices / (code+'.json')
    if not (movie.exists() and info.exists()):
        return None, 'No indexed full mix'
    q = json.loads(info.read_text(encoding='utf-8'))
    if (q.get('frames'), q.get('id'), q.get('fps')) != (frames, code, 48):
        return None, 'Full mix and project clocks differ'
    if signature(q['dialogue']) != signature(dialogue):
        return None, 'Speaker, text or timing changed'
    if sha(movie) != q['provenance']['source_master_sha256']:
        raise ValueError(f'{movie.name} checksum differs from indexed master')
    return (movie, q), 'Matched indexed full mix'


def stamp(frame, ass):
    tick = 100 if ass else 1000
    s, sub = divmod(round(frame*tick/48), tick)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f'{h}:{m:02d}:{s:02d}.{sub:02d}' if ass else f'{h:02d}:{m:02d}:{s:02d},{sub:03d}'


ASS = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speech,Noto Sans Telugu,69,&H00F4FCFF,&H00FFFFFF,&H0015111C,&H700B0813,-1,0,0,0,100,100,0,0,1,4,2,2,78,78,264,1
Style: Title,Noto Sans Telugu,84,&H009BD9FF,&H00FFFFFF,&H0015111C,&H700B0813,-1,0,0,0,100,100,0,0,1,4,2,8,66,66,138,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def captions(dialogue, shots):
    srt = []
    ass = [ASS]
    def event(a, b, style, text):
        # Plain text only. Ignore libass overrides from editor input.
        safe = ' '.join(text.replace('\\', ' ').replace('{', '(').replace('}', ')').split())
        ass.append(f'Dialogue: 0,{stamp(a, True)},{stamp(b, True)},{style},,0,0,0,,{safe}\n')
    for q in shots:
        title = q.get('onscreen_title')
        if title and title.get('overlay', True):
            event(title['start'], title['end'], 'Title', title['text'])
    for d in dialogue:
        t = ' '.join(d.get('subtitle_te', d['text_te']).split())
        if not t:
            continue
        a, b = d['start'], d['end']
        srt.append(f'{len(srt)+1}\n{stamp(a, False)} --> {stamp(b, False)}\n{t}\n\n')
        event(a, b, 'Speech', t)
    return ''.join(srt), ''.join(ass)


def validate_cues(cues, frames):
    if len(cues) > 5000:
        raise ValueError('Too many cues for one episode')
    for event in cues:
        when = checked_int(event['at'], 0, frames-1, 'audioCue.at')
        kind = event['kind']
        gain, pan = float(event.get('gain', 1)), float(event.get('pan', 0))
        if kind not in KINDS or not (0 <= gain <= 2 and -1 <= pan <= 1):
            raise ValueError('Invalid cue type, gain or pan: '+repr(event))
        yield dict(at=when, kind=kind, gain=gain, pan=pan)


def draft_effects(ep, frames):
    # Lightly mark beats from the script's audio directions. No replacement
    # dialogue. Editors can remove this heuristic with autoFoley: false.
    for scene in ep.get('scenes', []):
        words = scene.get('audio_palette', '').lower()
        for q in scene.get('shots', []):
            a, b = q['start'], min(frames, q['end'])
            room = b-a
            if room < 9:
                continue
            key = q.get('action', '').lower()
            for token, fx, share, gain in [
                ('walk|step|footfall|footstep|scuff', 'step', .17, .55),
                ('hit|fight|impact|clash|punch|strike', 'impact', .56, .57),
                ('heartbeat|pulse', 'heartbeat', .65, .62),
                ('water|pond|river|splash', 'water', .36, .45),
                ('cloth|wipe|sleeve', 'cloth', .45, .56),
                ('thunder|storm', 'thunder', .26, .41),
                ('glow|spark|ember', 'spark', .80, .36),
                ('bell|gong|chime', 'bell', .28, .49),
                ('hum|chant|resonance', 'hum', .40, .40),
            ]:
                if re.search(r'\b(?:'+token+r')', key+' '+words):
                    onset = a + round(room*share)
                    yield dict(at=onset, kind=fx, gain=gain, pan=-.22)
                    if fx in ('step', 'heartbeat') and onset+26 < b:
                        yield dict(at=onset+26, kind=fx, gain=.93*gain, pan=.16)


def decode(path, samples, master=False):
    """Decode at most one frame beyond the authorized length."""
    cmd = ['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',str(path),
           '-map','0:a:0','-ac','2','-ar','48000','-t',str((samples+1024)/48000),
           '-f','f32le','-']
    data = sp.check_output(cmd)
    if len(data) == 0:
        raise ValueError(f'{path.name} contains no samples')
    if not master and len(data) > samples*8:
        raise ValueError(f'{path.name} exceeds its {samples/48000:.4f} s window. Trim or retime the line.')
    if master and not samples*8 <= len(data) < (samples+1024)*8:
        raise ValueError(f'{path.name} duration does not match the episode')
    return data[:samples*8]


def prepare(args, ep, dialogue, frames, stem):
    voices, code = args.voices, args.episode
    mode = args.mode
    pair, reason = None, 'Explicit mode'
    if mode in ('auto','master'):
        pair, reason = find_master(voices, code, frames, dialogue)
    takes = [voices / f'{code}_{i:02d}.wav' for i in range(1, 1+len(dialogue))]
    if mode == 'auto':
        mode = 'master' if pair else ('takes' if any(t.is_file() for t in takes) else 'score')
    missing, files = [], {}
    if mode == 'master':
        if not pair:
            raise ValueError(reason)
        path, meta = pair
        stem.write_bytes(decode(path, frames*1000, True))
        files[path.name] = sha(path)
    elif mode == 'takes':
        meta = {}
        with stem.open('wb') as f:
            f.truncate(frames*8000)
            for d, path in zip(dialogue, takes):
                if not path.is_file():
                    missing.append(path.name)
                    continue
                payload = decode(path, (d['end']-d['start'])*1000)
                f.seek(d['start']*8000)
                f.write(payload)
                files[path.name] = sha(path)
        if not files:
            raise ValueError('No voice recordings found in '+str(voices))
    else:
        meta = {}
        missing = [t.name for t in takes]
    if args.require_dialogue and missing:
        raise ValueError('Missing recordings: '+', '.join(missing))
    return mode, meta, reason, missing, files


def run(args):
    script = json.loads(args.script.read_text(encoding='utf-8-sig'))
    ep, dialogue, shots, frames = unpack(script, args.episode)
    prefix = args.output
    if prefix.suffix == '.wav':
        prefix = prefix.with_suffix('')
    output = lambda extension: prefix.parent / (prefix.name+extension)
    if any(output(x).resolve()==args.script.resolve() for x in ('.json','.ass','.srt','.wav')):
        raise ValueError('Choose an output prefix different from the input script')
    if any(output(x).resolve().parent == args.voices.resolve() for x in ('.json','.wav')):
        raise ValueError('Keep output outside the voices directory')
    prefix.parent.mkdir(parents=True,exist_ok=True)
    number = checked_int(ep.get('number', int(args.episode[1:]) if re.fullmatch('E[0-9]{1,4}',args.episode) else 1), 0, 9999, 'episode number')
    seed = checked_int(ep.get('audioSeed', 54799 + number*8191), 1, 4294967295, 'audioSeed')
    cues = list(validate_cues(ep.get('audioCues', []), frames))
    srt, ass = captions(dialogue, shots)
    with tempfile.TemporaryDirectory(dir=prefix.parent, prefix='.audio-') as tmp:
        work = Path(tmp)
        stem = work/'stem.raw'
        mode, meta, reason, missing, files = prepare(args, ep, dialogue, frames, stem)
        auto = []
        if mode != 'master' and ep.get('autoFoley', True):
            auto = list(validate_cues(list(draft_effects(ep, frames)), frames))
        events = work/'events.txt'
        events.write_text(''.join('{at} {kind} {gain} {pan}\n'.format(**c) for c in auto+cues),encoding='ascii')
        engine = work/'mixer'
        if args.binary:
            engine = args.binary.resolve()
        else:
            sp.run([os.environ.get('CXX', 'c++'),'-std=c++17','-O2', str(ROOT/'mixer.cpp'),'-o',str(engine)],check=True)
        dest, meters = work/'stereo.wav', work/'meters.txt'
        stats = json.loads(sp.check_output([str(engine),str(frames),str(number),mode,str(events),str(stem),str(dest),str(meters),str(seed)]))
        with wave.open(str(dest),'rb') as track:
            if (track.getnchannels(),track.getframerate(),track.getsampwidth(),track.getnframes()) != (2,48000,2,frames*1000):
                raise RuntimeError('Wrong audio length or format')
        if not 0 < stats['peak'] < 1:
            raise RuntimeError('Silent or clipped track')
        envelope = [list(map(float, line.split())) for line in meters.read_text().splitlines()]
        if len(envelope)!=frames:
            raise RuntimeError('Incomplete waveform')
        peaks = [round(min(1, row[0]/stats['peak']), 4) for row in envelope]
        activity = meta.get('activity', [round(row[1], 4) for row in envelope])
        summary = dict(id=args.episode,mode=mode,fps=48,frames=frames,sampleRate=48000,channels=2,
                       dialogueLines=len(dialogue),missingTakes=missing,selection=reason,
                       voiceFiles=files,peakDbFS=round(20*math.log10(stats['peak']),2),
                       rmsDbFS=round(20*math.log10(stats['rms']),2),seed=seed,**stats)
        info = dict(**summary,dialogue=meta.get('dialogue',dialogue),activity=activity,peaks=peaks,
                    audioCues=cues,automaticFoley=auto,sourceSha256=sha(args.script),outputSha256=sha(dest))
        if 'provenance' in meta:
            info['provenance']=meta['provenance']
        for ext, content in [('.ass',ass),('.srt',srt),('.json',json.dumps(info,ensure_ascii=False,separators=(',',':'))+'\n')]:
            temp = work/('export'+ext)
            temp.write_text(content,encoding='utf-8')
            temp.replace(output(ext))
        dest.replace(output('.wav'))
    print(json.dumps(summary, ensure_ascii=False))
    return info


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('script', type=Path, help='Normalized series JSON, or an edited episode')
    p.add_argument('episode', help='Episode ID, e.g. E001')
    p.add_argument('output', type=Path, help='Output prefix for .wav/.json/.srt/.ass')
    p.add_argument('--mode',choices=['auto','score','master','takes'],default='auto')
    p.add_argument('--voices',type=Path,default=ROOT/'voices')
    p.add_argument('--require-dialogue',action='store_true',help='Fail on missing voice takes')
    p.add_argument('--binary',type=Path,help='Reuse a trusted, locally compiled mixer executable')
    args = p.parse_args()
    try:
        run(args)
    except (OSError,ValueError,TypeError,KeyError,RuntimeError,sp.CalledProcessError) as error:
        p.exit(1,'Audio export failed: '+str(error)+'\n')


if __name__ == '__main__':
    main()
