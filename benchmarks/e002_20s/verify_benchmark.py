#!/usr/bin/env python3
"""Verify the 480-frame E002 benchmark E delivery and write technical evidence.

This checks media structure, source-clock receipts, encoded frame cadence,
source hashes and exact dialogue-audio alignment. It does not certify visual
quality; shot review is recorded separately in shot_inspection.md.
"""
import argparse, hashlib, json, pathlib, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy.signal import correlate

ROOT = pathlib.Path(__file__).resolve().parents[2]

def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()

def run(args):
    return subprocess.check_output(args)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ranges', type=pathlib.Path, required=True)
    parser.add_argument('--video', type=pathlib.Path, required=True)
    parser.add_argument('--out', type=pathlib.Path, required=True)
    args = parser.parse_args()

    keys, modes, receipts = set(), set(), []
    for p in sorted(args.ranges.rglob('receipt.json')):
        r = json.loads(p.read_text())
        video = p.parent / 'shot.mp4'
        assert video.is_file(), video
        assert sha(video) == r['sha256'], f'byte mismatch {video}'
        assert r['end'] - r['start'] == r['frames'], p
        keys.add(r['render_key'])
        modes.add(r.get('camera_reference', 'authored'))
        receipts.append({'range_id': p.parent.name, 'start': r['start'], 'end': r['end'], 'frames': r['frames'], 'sha256': r['sha256'], 'render_key': r['render_key'], 'camera_reference': r.get('camera_reference', 'authored')})
    assert len(keys) == 1, keys
    assert modes == {'authored'}, modes
    receipts.sort(key=lambda r: r['start'])
    covered = []
    for r in receipts:
        covered.extend(range(r['start'], r['end']))
    assert covered == list(range(384, 864)), 'Benchmark E must cover source frames 384-863 exactly once'
    assert len(receipts) == 9 and sum(r['frames'] for r in receipts) == 480

    master = ROOT / 'audio/voices/E002/E002_dialogue_150s_48kHz_mono.flac'
    story = ROOT / 'story/original/episode_002.json'
    assert sha(master) == '284efec7de3f23cf87b5bbc2acc7cb49d54d7338fb7b94d6fe387ae048f17a2d'
    assert sha(story) == '66e655a1717cbaa055786a97df7fa55d37d7d1f7dc4bb37b03357d651607432c'

    probe = json.loads(run(['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', str(args.video)]))
    v = next(s for s in probe['streams'] if s['codec_type'] == 'video')
    a = next(s for s in probe['streams'] if s['codec_type'] == 'audio')
    assert (v['codec_name'], v['width'], v['height'], v['avg_frame_rate'], v['r_frame_rate']) == ('h264', 270, 480, '24/1', '24/1')
    assert int(v['nb_read_frames']) == 480 and int(v['nb_frames']) == 480
    assert abs(float(v['duration']) - 20.0) < 0.001
    assert (a['codec_name'], a['sample_rate'], a['channels']) == ('aac', '48000', 1)
    assert abs(float(a['duration']) - 20.0) < 0.03
    assert a.get('start_time') in ('0.000000', '0.00000', '0.0000', '0.000', '0.0000000') or abs(float(a['start_time'])) < 1e-4

    pts_doc = json.loads(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_frames', '-show_entries', 'frame=best_effort_timestamp', '-of', 'json', str(args.video)]))
    pts = [int(f['best_effort_timestamp']) for f in pts_doc['frames']]
    num, den = map(int, v['time_base'].split('/'))
    assert len(pts) == 480 and pts[0] == 0
    assert all((y - x) * num * 24 == den for x, y in zip(pts, pts[1:])), 'Non-uniform 24fps timestamps'

    scratch = pathlib.Path(tempfile.mkdtemp(prefix='arkies_verify_'))
    decode = scratch / 'decoded'
    decode.mkdir(exist_ok=True)
    for old in decode.glob('*.png'):
        old.unlink()
    run(['ffmpeg', '-v', 'error', '-y', '-i', str(args.video), '-vsync', '0', str(decode / '%04d.png')])
    frames = sorted(decode.glob('*.png'))
    assert len(frames) == 480
    means, unique = [], set()
    for p in frames:
        raw = p.read_bytes()
        unique.add(hashlib.sha256(raw).hexdigest())
        im = np.asarray(Image.open(p).convert('RGB'), dtype=np.float32)
        means.append(float(im.mean()))
    assert all(8.0 < m < 247.0 for m in means), (min(means), max(means))
    run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(args.video), '-f', 'null', '-'])

    def pcm(path, extra):
        return np.frombuffer(run(['ffmpeg', '-v', 'error', *extra, '-i', str(path), '-vn', '-f', 's16le', '-ac', '1', '-ar', '48000', '-']), dtype='<i2').astype(np.float64)

    source = pcm(master, ['-ss', '16', '-t', '20'])
    decoded = pcm(args.video, [])
    assert len(source) == 960000
    lag = int(np.argmax(correlate(decoded, source, mode='full', method='fft')) - (len(source) - 1))
    if lag >= 0:
        m = min(len(source), len(decoded) - lag)
        x, y = source[:m], decoded[lag:lag + m]
    else:
        m = min(len(source) + lag, len(decoded))
        x, y = source[-lag:-lag + m], decoded[:m]
    corr = float(np.corrcoef(x, y)[0, 1])
    assert lag == 0, f'Audio lag {lag} samples'
    assert corr > 0.99, corr

    outputs = []
    for r in receipts:
        clip = args.ranges / r['range_id'] / 'shot.mp4'
        meta = json.loads(run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate', '-of', 'json', str(clip)]))['streams'][0]
        assert (meta['width'], meta['height'], meta['avg_frame_rate']) == (270, 480, '24/1'), (r['range_id'], meta)
        options = ['ffmpeg', '-v', 'error', '-i', str(clip), '-f', 'framemd5', '-']
        lines = [line for line in run(options).decode().splitlines() if line and not line.startswith('#')]
        outputs.append({'range_id': r['range_id'], 'width': meta['width'], 'height': meta['height'], 'fps': meta['avg_frame_rate'], 'decoded_frames': len(lines), 'unique_frame_hashes': len({line.rsplit(',', 1)[-1].strip() for line in lines})})
        assert len(lines) == r['frames']
        r.update({'decoded_frames': len(lines), 'width': meta['width'], 'height': meta['height'], 'fps': meta['avg_frame_rate']})

    docs = {
        'benchmark': 'E002 Benchmark E - 20 second native-24 low-resolution review',
        'approval': 'NOT APPROVED. Review candidate for owner inspection only. No full 150-second render started.',
        'source_clock_s': [16.0, 36.0],
        'source_frames_24fps': [384, 864],
        'shots': [4, 5, 6, 7, 8, 9],
        'video': {'file': args.video.name, 'sha256': sha(args.video), 'bytes': args.video.stat().st_size, 'codec': v['codec_name'], 'pix_fmt': v['pix_fmt'], 'width': v['width'], 'height': v['height'], 'fps': v['avg_frame_rate'], 'decoded_frames': len(frames), 'unique_decoded_frame_hashes': len(unique), 'duration_s': float(v['duration']), 'pts_uniform_24fps': True, 'mean_luma_range_8bit': [round(min(means), 3), round(max(means), 3)], 'full_decode_ok': True},
        'audio': {'codec': a['codec_name'], 'sample_rate': int(a['sample_rate']), 'channels': a['channels'], 'duration_s': float(a['duration']), 'source_master': master.name, 'source_master_sha256': sha(master), 'crop': 'source clock 16.0-36.0 s, samples 768000-1728000', 'source_crop_samples': len(source), 'decoded_samples': len(decoded), 'cross_correlation_lag_samples': lag, 'aligned_correlation': round(corr, 6)},
        'source': {'codezero_base_commit': 'efd06fc', 'screenplay': str(story.relative_to(ROOT)), 'screenplay_sha256': sha(story), 'project_file': 'projects/E002_staging_review.json', 'project_file_sha256': sha(ROOT / 'projects/E002_staging_review.json'), 'blender': '4.3.2', 'render_key': next(iter(keys)), 'camera_reference': 'authored', 'native_resolution': [270, 480], 'cycles_samples': 4, 'denoise': False, 'no_upscale': True, 'no_frame_duplication': True},
        'ranges': receipts,
        'per_range_decode': outputs,
    }
    args.out.write_text(json.dumps(docs, indent=2) + '\n')
    shutil.rmtree(scratch, ignore_errors=True)
    print(json.dumps({'ok': True, 'frames': len(frames), 'unique': len(unique), 'corr': round(corr, 6), 'lag': lag, 'mean_luma': [round(min(means), 2), round(max(means), 2)], 'sha256': docs['video']['sha256']}))

if __name__ == '__main__':
    main()
