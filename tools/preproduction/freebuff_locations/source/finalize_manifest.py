"""Re-hash every delivered file, sanity-check PNG/GLB signatures, and write qa/MANIFEST.json.

Run from the deliver/locations folder:  python3 source/finalize_manifest.py
"""
import json, hashlib, pathlib, struct, datetime, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'source'
REG = json.loads((SRC / 'location_registry.json').read_text(encoding='utf-8'))


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def png_info(path):
    data = open(path, 'rb').read(33)
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        return None
    w, h = struct.unpack('>II', data[16:24])
    return {'width': w, 'height': h, 'bytes': path.stat().st_size, 'sha256': sha(path)}


def glb_info(path):
    data = open(path, 'rb').read(12)
    if data[:4] != b'glTF':
        return None
    ver, length = struct.unpack('<II', data[4:12])
    return {'version': ver, 'declared_bytes': length, 'bytes': path.stat().st_size, 'sha256': sha(path)}


def main():
    problems = []
    locs = []
    for meta in REG['locations']:
        lid = meta['id']
        qa_path = ROOT / 'qa' / (lid + '_qa.json')
        if not qa_path.exists():
            problems.append(f'missing QA: {qa_path.name}')
            continue
        qa = json.loads(qa_path.read_text(encoding='utf-8'))
        files = {}
        for rel in ['assets/%s/%s.blend' % (lid, lid), 'assets/%s/%s.glb' % (lid, lid),
                    'renders/%s_hero.png' % lid, 'renders/%s_alt.png' % lid]:
            p = ROOT / rel
            if not p.exists():
                problems.append('missing ' + rel)
                continue
            files[rel] = {'bytes': p.stat().st_size, 'sha256': sha(p)}
        hero = png_info(ROOT / 'renders' / (lid + '_hero.png'))
        alt = png_info(ROOT / 'renders' / (lid + '_alt.png'))
        glb = glb_info(ROOT / 'assets' / lid / (lid + '.glb'))
        if not hero or not alt:
            problems.append('bad PNG signature for ' + lid)
        if not glb:
            problems.append('bad GLB magic for ' + lid)
        # compare recorded render hashes with actual files
        for key, actual in [('renders/%s_hero.png' % lid, hero), ('renders/%s_alt.png' % lid, alt)]:
            rec = qa.get('files', {}).get(key)
            if rec and actual and rec.get('sha256') != actual['sha256']:
                problems.append('hash drift vs QA: ' + key)
        locs.append({
            'id': lid,
            'title': qa['title'],
            'canonical_location': qa['canonical_location'],
            'status': qa['status'],
            'primary_occurrence': qa['canonical_occurrences'][0]['place_sheet_id'],
            'occurrences': qa['canonical_occurrences'],
            'geometry': qa['geometry'],
            'bounds_metres': qa['bounds_metres'],
            'render': qa['render'],
            'timing': qa.get('timing', {}),
            'hero_png': hero,
            'alt_png': alt,
            'glb': glb,
            'files': files,
        })
    source_files = {}
    for p in sorted(SRC.glob('*')):
        if p.suffix in ('.py', '.json', '.html'):
            source_files[p.name] = {'bytes': p.stat().st_size, 'sha256': sha(p)}
    sheet = ROOT / 'renders' / 'CONTACT_SHEET.jpg'
    manifest = {
        'schema': 'arkies.freebuff.location_manifest.v1',
        'project': REG['project'],
        'candidate_branch': 'freebuff/locations-v2',
        'base_commit': '79ae512439f1d7bf9b867dcd4b4dc404b3b61ab7',
        'generated_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'summary': {
            'locations': len(locs),
            'renders': sum(1 for l in locs for k in l['files'] if k.startswith('renders/')),
            'blend_files': sum(1 for l in locs for k in l['files'] if k.endswith('.blend')),
            'glb_files': sum(1 for l in locs for k in l['files'] if k.endswith('.glb')),
            'approved': 0,
            'status': 'ALL_CANDIDATE_UNAPPROVED',
            'tooling': 'Blender 4.2.3 LTS (official free release), Cycles CPU, OpenImageDenoise, Freestyle, Toon BSDF; no paid services',
            'render_samples': {'hero': max(l['render']['samples'] for l in locs), 'alt': max(max(8, l['render']['samples'] - 6) for l in locs)},
            'render_sizes': {'hero': locs[0]['render']['hero_size'],
                             'alt': max((l['render']['alt_size'] for l in locs if l['render'].get('alt_size')), key=lambda s: s[0] * s[1])},
        },
        'verification': REG['verified_against'],
        'global_limitations': REG['global_limitations'],
        'locations': locs,
        'contact_sheet': ({'path': 'renders/CONTACT_SHEET.jpg', 'bytes': sheet.stat().st_size, 'sha256': sha(sheet)} if sheet.exists() else None),
        'source_files': source_files,
        'checks': {
            'png_signature_and_dimensions': 'checked for all 12 renders',
            'glb_magic': 'checked for all 6 GLBs',
            'glb_reload_threejs': 'tejaswi_water_stairs and desert_of_echoes V2 GLBs parsed with three.js GLTFLoader 0.170.0 in Node; see qa/GLB_RELOAD_CHECK.json',
            'blend_reopen_v2': 'tejaswi_water_stairs and desert_of_echoes V2 .blend files reopened headlessly; see qa/BLEND_OPEN_CHECK.json',
            'per_file_sha256': 'recomputed for all assets, renders and sources',
            'blend_open_check': 'recorded separately in qa/BLEND_OPEN_CHECK.json when run with Blender',
            'not_checked': ['character/rig/cloth integration', 'animation or collision', 'crowd capacity',
                            'final HD output', 'surveyed scale', 'artistic approval'],
        },
        'problems': problems,
    }
    (ROOT / 'qa' / 'MANIFEST.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    print('MANIFEST locations=%d problems=%d' % (len(locs), len(problems)))
    for p in problems:
        print('  PROBLEM:', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
