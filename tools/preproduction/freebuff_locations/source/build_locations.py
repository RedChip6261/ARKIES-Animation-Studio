"""ARKIES | Freebuff location build driver.

Usage (from the deliver/locations folder):
  blender -b -t 4 --python source/build_locations.py -- <location_id|all> [options]

Options:
  --out DIR        output root (default: parent of this source folder)
  --res 960x540    hero render size (default 960x540)
  --alt-res 800x450
  --samples 20     Cycles samples (default 20)
  --no-render      build, save .blend and export .glb only
  --no-glb         skip the GLB export
  --no-alt         skip the second camera render
"""
import sys, os, json, time, hashlib, pathlib, importlib, datetime

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import arkies_cel as C

REG = json.loads((HERE / 'location_registry.json').read_text(encoding='utf-8'))
LOCS = REG['locations']


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    opts = {'target': 'all', 'out': str(HERE.parent), 'res': '960x540', 'alt_res': '800x450',
            'samples': '20', 'render': True, 'glb': True, 'alt': True}
    rest = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith('--'):
            k = a[2:].replace('-', '_')
            if k in ('no_render',):
                opts['render'] = False
            elif k in ('no_glb',):
                opts['glb'] = False
            elif k in ('no_alt',):
                opts['alt'] = False
            else:
                opts[k] = argv[i + 1]
                i += 1
        else:
            rest.append(a)
        i += 1
    if rest:
        opts['target'] = rest[0]
    return opts


def run(loc_id, opts):
    meta = next(x for x in LOCS if x['id'] == loc_id)
    root = pathlib.Path(opts['out'])
    out_blend = root / 'assets' / loc_id
    out_rend = root / 'renders'
    out_qa = root / 'qa'
    for d in (out_blend, out_rend, out_qa):
        d.mkdir(parents=True, exist_ok=True)
    res_x, res_y = [int(v) for v in opts['res'].lower().split('x')]
    alt_x, alt_y = [int(v) for v in opts['alt_res'].lower().split('x')]
    samples = int(opts['samples'])

    C.reset_scene()
    mod = importlib.import_module(meta['module'])
    b = C.Build()
    scn = mod.build(b)
    stats = b.emit()
    if hasattr(mod, 'post_emit'):
        mod.post_emit(scn)
    bounds = C.scene_bounds()

    top, hor, amb, amb_s, cam_s, ymid = scn['world']
    C.make_world(top, hor, amb, amb_s, cam_s, ymid)
    n, az, el, en, colr, ang = scn['sun']
    C.add_sun(n, az, el, en, colr, ang)
    for (nm, loc, tgt, en, colr, size) in scn.get('areas', []):
        C.add_light(nm, 'AREA', loc, en, colr, tgt, size)
    for p in scn.get('points', []):
        if p:
            C.add_light('Practical deepam', 'POINT', p, scn.get('point_energy', 26), (1.0, 0.55, 0.2), None, 0.16)
    hl, ht, hlens, hshift = scn['hero']
    cam_hero = C.add_camera('Hero camera', hl, ht, hlens, 36.0, hshift)
    cam_alt = None
    if scn.get('alt'):
        al, at, alens, ashift = scn['alt']
        cam_alt = C.add_camera('Alt camera', al, at, alens, 36.0, ashift)
    ink_hex, line_px = scn.get('ink', ('#1d1310', 1.25))
    C.setup_render(res_x, res_y, samples, ink_hex, line_px)
    bpy.context.scene.camera = cam_hero

    blend_path = out_blend / (loc_id + '.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)

    record = {
        'id': loc_id,
        'title': meta['title'],
        'canonical_location': meta['canonical_location'],
        'canonical_occurrences': meta['occurrences'],
        'screenplay_evidence': meta['evidence'],
        'world_sheet_reference': meta['world_reference'],
        'status': 'CANDIDATE_UNAPPROVED',
        'asset_kind': 'stylised editable environment candidate (no characters)',
        'units': 'metres, Blender Z-up; GLB exported Y-up',
        'geometry': stats,
        'bounds_metres': {'min': bounds[0], 'max': bounds[1]},
        'palette_materials': sorted({k[1] for k in b.buckets.keys()}),
        'cameras': {'hero': {'location': hl, 'target': ht, 'lens_mm': hlens, 'shift_y': hshift},
                    'alt': ({'location': scn['alt'][0], 'target': scn['alt'][1], 'lens_mm': scn['alt'][2], 'shift_y': scn['alt'][3]} if scn.get('alt') else None)},
        'render': {'engine': 'CYCLES', 'device': 'CPU', 'denoiser': 'OPENIMAGEDENOISE', 'samples': samples,
                   'hero_size': [res_x, res_y], 'alt_size': [alt_x, alt_y] if scn.get('alt') else None,
                   'style': 'Toon BSDF cel palette + Freestyle ink lines; Standard view transform'},
        'blender_version': bpy.app.version_string,
        'source_sha256': {f: C.sha256_file(HERE / f) for f in sorted(os.listdir(HERE)) if f.endswith('.py') or f.endswith('.json')},
        'built_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'limitations': REG['global_limitations'] + meta.get('limitations', []),
        'files': {},
    }
    timing = {}
    if opts['render']:
        hero_png = out_rend / (loc_id + '_hero.png')
        timing['hero_render_seconds'] = C.render_still(hero_png, cam_hero, res_x, res_y, samples)
        record['files']['renders/' + hero_png.name] = {'bytes': hero_png.stat().st_size, 'sha256': C.sha256_file(hero_png)}
        if cam_alt is not None and opts['alt']:
            alt_png = out_rend / (loc_id + '_alt.png')
            timing['alt_render_seconds'] = C.render_still(alt_png, cam_alt, alt_x, alt_y, max(8, samples - 6))
            record['files']['renders/' + alt_png.name] = {'bytes': alt_png.stat().st_size, 'sha256': C.sha256_file(alt_png)}
    record['timing'] = timing
    record['files']['assets/' + loc_id + '/' + blend_path.name] = {'bytes': blend_path.stat().st_size, 'sha256': C.sha256_file(blend_path)}
    if opts['glb']:
        glb_path = out_blend / (loc_id + '.glb')
        C.swap_to_pbr()
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format='GLB', export_apply=True,
                                  export_cameras=False, export_lights=False, export_yup=True,
                                  export_materials='EXPORT', use_selection=False,
                                  export_animations=True, export_force_sampling=True)
        record['files']['assets/' + loc_id + '/' + glb_path.name] = {'bytes': glb_path.stat().st_size, 'sha256': C.sha256_file(glb_path)}
        record['glb_note'] = 'GLB carries Principled PBR approximations of the same palette for Three.js review; the .blend keeps the canonical Toon/Freestyle cel look.'
    (out_qa / (loc_id + '_qa.json')).write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding='utf-8')
    print('FF_LOCATION_DONE', loc_id, json.dumps({'objects': stats['objects'], 'verts': stats['verts'], 'faces': stats['faces'],
                                                   'timing': timing, 'blend_bytes': blend_path.stat().st_size}))
    return record


def main():
    opts = parse_args()
    ids = [x['id'] for x in LOCS] if opts['target'] == 'all' else [opts['target']]
    for lid in ids:
        run(lid, opts)


if __name__ == '__main__':
    main()
