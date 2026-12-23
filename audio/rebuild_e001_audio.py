#!/usr/bin/env python3
"""Rebuild E001 audio with clean demucs-isolated Telugu vocals, male-shifted
Krishna voice (formant-preserving rubberband + chest EQ), and an all-new
cinematic Pallavapadu score, ambience, and SFX bed at 48 kHz stereo.

Preserves original audio/voices/E001.m4a untouched.
Outputs to audio/voices_v2/E001.{m4a,json} (compatible with audio/mix.py --voices).
"""
from __future__ import annotations

import hashlib
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, filtfilt, resample_poly

ROOT = Path(__file__).resolve().parents[1]
ORIG_JSON = ROOT / "audio" / "voices" / "E001.json"
VOCALS_WAV = Path("/tmp/demucs_e001/htdemucs/E001/vocals.wav")
OUT_DIR = ROOT / "audio" / "voices_v2"
SR = 48000
DUR = 150.0
N = int(SR * DUR)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lp(x: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    b, a = butter(order, min(cutoff / (SR / 2), 0.99), btype="low")
    return filtfilt(b, a, x, axis=0)


def hp(x: np.ndarray, cutoff: float, order: int = 2) -> np.ndarray:
    b, a = butter(order, max(cutoff / (SR / 2), 1e-4), btype="high")
    return filtfilt(b, a, x, axis=0)


def bp(x: np.ndarray, lo: float, hi: float, order: int = 2) -> np.ndarray:
    b, a = butter(order, [max(lo / (SR / 2), 1e-4), min(hi / (SR / 2), 0.99)], btype="band")
    return filtfilt(b, a, x, axis=0)


def smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def est_f0(seg: np.ndarray, rate: int = SR) -> float | None:
    x = seg.mean(axis=1) if seg.ndim > 1 else seg
    win = int(rate * 0.04)
    hop = int(rate * 0.015)
    min_l, max_l = int(rate / 380), int(rate / 65)
    vals = []
    for i in range(0, len(x) - win, hop):
        fr = x[i : i + win] * np.hanning(win)
        e = np.dot(fr, fr)
        if e < 2e-4 * win:
            continue
        ac = np.correlate(fr, fr, mode="full")[win - 1 :]
        lag = min_l + int(np.argmax(ac[min_l:max_l]))
        if ac[lag] > 0.35 * ac[0]:
            vals.append(rate / lag)
    return round(float(np.median(vals)), 1) if vals else None


def rubberband_shift(seg: np.ndarray, ratio: float, eq_chain: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "in.wav"
        dst = Path(td) / "out.wav"
        sf.write(src, seg, SR, subtype="PCM_24")
        af = (
            f"rubberband=pitch={ratio:.4f}:formant=shifted:pitchq=quality:transients=smooth,"
            f"{eq_chain}"
        )
        subprocess.run(
            ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y", "-i", str(src), "-af", af, str(dst)],
            check=True,
        )
        out, _ = sf.read(dst, dtype="float64", always_2d=True)
    # Match exact length
    if len(out) > len(seg):
        out = out[: len(seg)]
    elif len(out) < len(seg):
        pad = np.zeros((len(seg) - len(out), 2), dtype="float64")
        out = np.vstack([out, pad])
    return out


def build_vocals(dialogue: list[dict]) -> tuple[np.ndarray, dict]:
    raw, src_sr = sf.read(VOCALS_WAV, dtype="float64", always_2d=True)
    if src_sr != SR:
        # Clean rational resample 44100 -> 48000 (160/147)
        raw = resample_poly(raw, 160, 147, axis=0)
    if len(raw) >= N:
        voc = raw[:N].copy()
    else:
        voc = np.vstack([raw, np.zeros((N - len(raw), 2), dtype="float64")])

    # Soft gate strictly outside all dialogue windows (zero old bleed!)
    gate = np.full(N, 0.04, dtype="float64")
    pad_s = int(0.18 * SR)
    xf_s = int(0.12 * SR)
    for d in dialogue:
        a = max(0, int(d["start"] / 48.0 * SR) - pad_s)
        b = min(N, int(d["end"] / 48.0 * SR) + pad_s)
        gate[a:b] = 1.0
        if a > xf_s:
            gate[a - xf_s : a] = np.maximum(gate[a - xf_s : a], smoothstep(np.linspace(0, 1, xf_s)))
        if b + xf_s < N:
            gate[b : b + xf_s] = np.maximum(gate[b : b + xf_s], smoothstep(np.linspace(1, 0, xf_s)))
    voc *= gate[:, None]

    # Global clean vocal polish (warm clarity, kill low rumble)
    voc = hp(voc, 75.0, order=2)

    # Shift Krishna's female-range lines down into a consistent youthful male hero range (~145-170 Hz)
    krishna_eq = (
        "equalizer=f=155:width_type=o:w=1.2:g=3.6,"
        "equalizer=f=320:width_type=o:w=1.1:g=1.8,"
        "equalizer=f=2800:width_type=o:w=1.4:g=1.6,"
        "equalizer=f=5200:width_type=o:w=1.2:g=-1.8,"
        "lowpass=f=11000"
    )
    fade_len = int(0.04 * SR)
    stats = []
    for idx, d in enumerate(dialogue):
        if d["characterId"] not in ("krishna",):
            continue
        a = max(0, int(d["start"] / 48.0 * SR) - int(0.06 * SR))
        b = min(N, int(d["end"] / 48.0 * SR) + int(0.08 * SR))
        seg = voc[a:b].copy()
        before_f0 = est_f0(seg) or 230.0
        # Target youthful male ~146 Hz; clamp ratio cleanly to avoid artifacts
        ratio = float(np.clip(148.0 / before_f0, 0.59, 0.74))
        shifted = rubberband_shift(seg, ratio, krishna_eq)
        # Preserve original RMS loudness on each shifted line
        rms_in = np.sqrt(np.mean(seg**2) + 1e-12)
        rms_out = np.sqrt(np.mean(shifted**2) + 1e-12)
        shifted *= min(1.8, rms_in / rms_out) * 1.08
        after_f0 = est_f0(shifted)
        # Cosine crossfade edges
        win = np.ones(len(shifted), dtype="float64")
        f = min(fade_len, len(shifted) // 6)
        win[:f] = smoothstep(np.linspace(0, 1, f))
        win[-f:] = smoothstep(np.linspace(1, 0, f))
        voc[a:b] = voc[a:b] * (1.0 - win[:, None]) + shifted * win[:, None]
        stats.append({"idx": idx, "before_hz": before_f0, "ratio": round(ratio, 3), "after_hz": after_f0})

    # Gentle compression-style soft leveler across all dialogue so voices sit evenly
    peak = np.max(np.abs(voc)) + 1e-9
    voc = np.tanh((voc / peak) * 1.45) / math.tanh(1.45) * 0.78
    return voc, {"krishna_shifts": stats}


def tanpura_pluck(buf: np.ndarray, t0: float, freq: float, dur: float, gain: float, pan: float = 0.0) -> None:
    s = int(t0 * SR)
    n = min(N - s, int(dur * SR))
    if s < 0 or n <= 0:
        return
    t = np.arange(n, dtype="float64") / SR
    # Warm rich string harmonics with gentle jawari shimmer (zero harsh saw!)
    sig = (
        0.58 * np.sin(2 * np.pi * freq * t)
        + 0.28 * np.sin(2 * np.pi * freq * 2.002 * t + 0.15) * np.exp(-0.55 * t)
        + 0.14 * np.sin(2 * np.pi * freq * 3.005 * t + 0.4) * np.exp(-0.9 * t)
        + 0.07 * np.sin(2 * np.pi * freq * 4.008 * t) * np.exp(-1.5 * t)
    )
    env = smoothstep(t / 0.045) * np.exp(-t / (dur * 0.42))
    out = sig * env * gain
    buf[s : s + n, 0] += out * math.sqrt(0.5 * (1.0 - pan))
    buf[s : s + n, 1] += out * math.sqrt(0.5 * (1.0 + pan))


def bansuri_note(buf: np.ndarray, t0: float, freq: float, dur: float, gain: float, pan: float, rng: np.random.Generator) -> None:
    s = int(t0 * SR)
    n = min(N - s, int(dur * SR))
    if s < 0 or n <= 0:
        return
    t = np.arange(n, dtype="float64") / SR
    # Gentle expressive vibrato + subtle breath air
    vib = 1.0 + 0.0055 * np.sin(2 * np.pi * 4.8 * t) * smoothstep((t - 0.18) / 0.35)
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    tone = 0.78 * np.sin(ph) + 0.18 * np.sin(2 * ph + 0.1) + 0.04 * np.sin(3 * ph)
    breath = bp(rng.standard_normal(n), max(250, freq * 0.8), min(4500, freq * 3.5), order=2) * 0.055
    att = smoothstep(t / 0.14)
    rel = smoothstep((dur - t) / min(0.35, dur * 0.35))
    env = att * rel
    out = (tone + breath) * env * gain
    buf[s : s + n, 0] += out * math.sqrt(0.5 * (1.0 - pan))
    buf[s : s + n, 1] += out * math.sqrt(0.5 * (1.0 + pan))


def string_pad(buf: np.ndarray, t0: float, t1: float, freqs: list[float], gain: float) -> None:
    s, e = int(t0 * SR), min(N, int(t1 * SR))
    n = e - s
    if s < 0 or n <= 0:
        return
    t = np.arange(n, dtype="float64") / SR
    dur = n / SR
    l = np.zeros(n, dtype="float64")
    r = np.zeros(n, dtype="float64")
    for k, f in enumerate(freqs):
        det = 1.0 + (k - len(freqs) / 2) * 0.0012
        # Soft bowed chord (fundamental + gentle 2nd & 3rd)
        w1 = np.sin(2 * np.pi * f * det * t) + 0.25 * np.sin(2 * np.pi * f * 2.0 * det * t + 0.3)
        w2 = np.sin(2 * np.pi * f * (2.0 - det) * t + 0.8) + 0.22 * np.sin(2 * np.pi * f * 2.0 * (2.0 - det) * t)
        l += w1 / len(freqs)
        r += w2 / len(freqs)
    env = smoothstep(t / min(1.8, dur * 0.3)) * smoothstep((dur - t) / min(2.2, dur * 0.32))
    l = lp(l, 920.0, order=2) * env * gain
    r = lp(r, 920.0, order=2) * env * gain
    buf[s:e, 0] += l
    buf[s:e, 1] += r


def bell_hit(buf: np.ndarray, t0: float, freq: float, gain: float, dur: float = 6.5, pan: float = 0.0) -> None:
    s = int(t0 * SR)
    n = min(N - s, int(dur * SR))
    if s < 0 or n <= 0:
        return
    t = np.arange(n, dtype="float64") / SR
    partials = [(1.0, 0.52, 0.55), (2.0, 0.26, 0.9), (2.76, 0.14, 1.35), (4.07, 0.08, 2.2)]
    sig = sum(amp * np.sin(2 * np.pi * freq * mult * t) * np.exp(-dec * t) for mult, amp, dec in partials)
    env = smoothstep(t / 0.008)
    out = sig * env * gain
    buf[s : s + n, 0] += out * math.sqrt(0.5 * (1.0 - pan))
    buf[s : s + n, 1] += out * math.sqrt(0.5 * (1.0 + pan))


def heartbeat_pair(buf: np.ndarray, t0: float, gain: float) -> None:
    for off, f0, g in [(0.0, 56.0, gain), (0.24, 48.0, gain * 0.72)]:
        s = int((t0 + off) * SR)
        n = min(N - s, int(0.28 * SR))
        if s < 0 or n <= 0:
            continue
        t = np.arange(n, dtype="float64") / SR
        sig = np.sin(2 * np.pi * (f0 * t + 0.12 * (1 - np.exp(-32 * t)))) * np.exp(-18 * t) * smoothstep(t / 0.01)
        buf[s : s + n, 0] += sig * g
        buf[s : s + n, 1] += sig * g


def cloth_wipe(buf: np.ndarray, t0: float, dur: float, gain: float, rng: np.random.Generator) -> None:
    s = int(t0 * SR)
    n = min(N - s, int(dur * SR))
    if s < 0 or n <= 0:
        return
    t = np.arange(n, dtype="float64") / SR
    noise = rng.standard_normal(n)
    swish = bp(noise, 700, 3400, order=2)
    env = np.sin(np.pi * t / dur) ** 2.1
    pan = np.linspace(-0.25, 0.25, n)
    buf[s : s + n, 0] += swish * env * gain * np.sqrt(0.5 * (1 - pan))
    buf[s : s + n, 1] += swish * env * gain * np.sqrt(0.5 * (1 + pan))


def stone_shimmer(buf: np.ndarray, t0: float, dur: float, gain: float) -> None:
    s = int(t0 * SR)
    n = min(N - s, int(dur * SR))
    if s < 0 or n <= 0:
        return
    t = np.arange(n, dtype="float64") / SR
    # Radiant blue energy swell (crystalline fifths + warm harmonic lift)
    sig = (
        0.35 * np.sin(2 * np.pi * 293.66 * t)
        + 0.28 * np.sin(2 * np.pi * 440.0 * t + 0.2)
        + 0.22 * np.sin(2 * np.pi * 587.33 * t + 0.5)
        + 0.15 * np.sin(2 * np.pi * 880.0 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.2 * t))
    )
    env = smoothstep(t / (dur * 0.42)) * smoothstep((dur - t) / (dur * 0.35))
    buf[s : s + n, 0] += sig * env * gain * 0.72
    buf[s : s + n, 1] += sig * env * gain * 0.72


def build_score_and_ambience() -> np.ndarray:
    rng = np.random.default_rng(20261222)
    bed = np.zeros((N, 2), dtype="float64")
    t = np.arange(N, dtype="float64") / SR

    # 1. Clean airy Pallavapadu breeze (gentle stereo wind, NO muddy sub-drone!)
    wl = bp(rng.standard_normal(N), 240, 1400, order=2)
    wr = bp(rng.standard_normal(N), 260, 1500, order=2)
    swell = 0.65 + 0.35 * np.sin(2 * np.pi * 0.065 * t + 0.4)
    bed[:, 0] += wl * 0.011 * swell
    bed[:, 1] += wr * 0.011 * swell

    # Subtle distant morning birds in Scene 1 & twilight crickets hint in Scene 3
    for bt in [0.9, 3.4, 7.8, 12.6, 36.2, 46.5, 62.1, 129.0]:
        f = float(rng.uniform(2200, 3400))
        bansuri_note(bed, bt, f, 0.11, 0.008, float(rng.uniform(-0.7, 0.7)), rng)
        bansuri_note(bed, bt + 0.14, f * 1.18, 0.09, 0.006, float(rng.uniform(-0.7, 0.7)), rng)

    # 2. Scene 1 (0-50s): Warm D-based tanpura (paused during Krishna's silent test 23.8-34.0s!)
    tp_pattern = [146.83, 110.0, 146.83, 73.42]  # D3, A2, D3, D2
    cur = 0.2
    idx = 0
    while cur < 145.0:
        # Honor canon dry silence during Krishna's failed stone touch!
        if 23.8 <= cur <= 33.8:
            cur += 1.6
            continue
        gain = 0.042 if cur < 23.8 else 0.030 if cur < 98.0 else 0.036
        tanpura_pluck(bed, cur, tp_pattern[idx % 4], 4.2, gain, pan=(-0.22 if idx % 2 else 0.22))
        cur += 1.85
        idx += 1

    # Morning courtyard strings & bansuri melody (calm, cinematic, Indian pentatonic D-E-F#-A-B)
    string_pad(bed, 0.0, 23.5, [146.83, 220.0, 293.66], 0.055)
    for nt, nf, nd, npan in [
        (0.6, 293.66, 2.6, -0.25),
        (3.6, 329.63, 1.8, -0.15),
        (5.6, 369.99, 2.8, 0.1),
        (11.6, 440.0, 2.2, 0.2),
        (14.0, 369.99, 2.0, -0.1),
        (34.5, 293.66, 2.4, -0.2),
        (45.2, 329.63, 3.0, 0.15),
    ]:
        bansuri_note(bed, nt, nf, nd, 0.032, npan, rng)

    # Shiva Shakti Stone activation (15.5s..18.9s)
    stone_shimmer(bed, 15.6, 3.1, 0.085)
    bell_hit(bed, 16.4, 587.33, 0.045, dur=4.5, pan=0.1)

    # Tension low chord when Krishna fails (dry silence + quiet heart-drop)
    string_pad(bed, 24.4, 33.4, [146.83, 155.56], 0.018)  # subtle tense minor 2nd air

    # 3. Scene 2 (50-100s): Restrained emotional strings (Dm -> Bb -> C -> Dm)
    string_pad(bed, 50.0, 64.0, [146.83, 174.61, 220.0], 0.052)
    string_pad(bed, 64.0, 79.0, [116.54, 174.61, 233.08], 0.055)
    string_pad(bed, 79.0, 91.5, [130.81, 196.0, 261.63], 0.062)
    string_pad(bed, 91.5, 101.0, [146.83, 220.0, 293.66], 0.060)
    # Tender bansuri lines for saffron-hem reassurance
    for nt, nf, nd, npan in [
        (82.4, 392.0, 2.5, 0.2),
        (85.0, 440.0, 2.2, -0.15),
        (95.6, 523.25, 2.0, 0.12),
        (97.8, 440.0, 2.8, -0.2),
    ]:
        bansuri_note(bed, nt, nf, nd, 0.036, npan, rng)

    # 4. Scene 3 (100-150s): Cloth wipe, shimmer reveal, heartbeat, single bell, soaring resolve
    string_pad(bed, 100.5, 114.0, [146.83, 220.0, 261.63], 0.048)
    cloth_wipe(bed, 114.4, 1.3, 0.065, rng)
    cloth_wipe(bed, 115.8, 1.2, 0.050, rng)
    stone_shimmer(bed, 117.0, 3.8, 0.068)
    string_pad(bed, 119.0, 134.5, [116.54, 174.61, 220.0, 293.66], 0.062)

    # Wrist seal pulse (134.8..141.5s) — muffled heartbeat + single bronze temple bell overtone!
    for ht in [134.9, 136.05, 137.2, 138.35, 139.5, 140.7]:
        heartbeat_pair(bed, ht, 0.135)
    bell_hit(bed, 135.2, 293.66, 0.088, dur=7.5, pan=0.0)
    stone_shimmer(bed, 136.2, 3.6, 0.045)

    # Warm hopeful finale walking home down Pallavapadu lane
    string_pad(bed, 139.5, 150.0, [146.83, 220.0, 293.66, 369.99], 0.072)
    for nt, nf, nd, npan in [
        (140.2, 369.99, 2.4, -0.18),
        (142.8, 440.0, 2.4, 0.15),
        (145.6, 587.33, 3.6, 0.0),
    ]:
        bansuri_note(bed, nt, nf, nd, 0.038, npan, rng)

    # Subtle stereo room sheen (clean soft feedback delays, zero harsh metallic ring)
    wet = np.zeros_like(bed)
    for d_ms, g in [(95, 0.16), (173, 0.12), (281, 0.08)]:
        ds = int(d_ms * SR / 1000)
        wet[ds:, 0] += bed[:-ds, 1] * g
        wet[ds:, 1] += bed[:-ds, 0] * g
    bed = bed + lp(wet, 3200.0, order=2)

    # Clean fade-in & fade-out
    fin = int(0.6 * SR)
    fout = int(2.2 * SR)
    bed[:fin] *= smoothstep(np.linspace(0, 1, fin))[:, None]
    bed[-fout:] *= smoothstep(np.linspace(1, 0, fout))[:, None]
    return bed


def main() -> None:
    if not VOCALS_WAV.is_file():
        raise FileNotFoundError(f"Run demucs first: missing {VOCALS_WAV}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads(ORIG_JSON.read_text(encoding="utf-8"))
    dialogue = meta["dialogue"]

    vocals, vinfo = build_vocals(dialogue)
    bed = build_score_and_ambience()

    # Smooth look-ahead sidechain ducking on background score while voices speak
    blk = 480  # 10 ms
    nb = (N + blk - 1) // blk
    det = np.zeros(nb, dtype="float64")
    for i in range(nb):
        seg = vocals[i * blk : min(N, (i + 1) * blk)]
        rms = float(np.sqrt(np.mean(seg**2)))
        det[i] = np.clip((rms - 0.008) / 0.045, 0.0, 1.0)
    # 60ms look-ahead & smooth 350ms release
    env = np.zeros(nb, dtype="float64")
    cur = 0.0
    for i in range(nb):
        peak = float(np.max(det[i : min(nb, i + 6)]))
        cur += (peak - cur) * (0.28 if peak > cur else 0.045)
        env[i] = cur
    duck = 1.0 - 0.58 * np.repeat(env, blk)[:N]
    mix = vocals * 0.92 + bed * duck[:, None] * 0.95

    # Measure raw mix before EBU R128 loudnorm
    raw_wav = Path("/tmp/e001_v2_raw.wav")
    sf.write(raw_wav, np.clip(mix, -0.99, 0.99), SR, subtype="PCM_24")

    # Encode final 48 kHz stereo AAC with loudnorm (-16 LUFS, -1.5 dBTP)
    out_m4a = OUT_DIR / "E001.m4a"
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y",
            "-i", str(raw_wav),
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000",
            "-t", "150",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
            "-movflags", "+faststart",
            str(out_m4a),
        ],
        check=True,
    )

    # Also save studio-preview mp3 (optional quick listening) & exact E001.json index matching mix.py schema
    out_mp3 = OUT_DIR / "E001.mp3"
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y", "-i", str(out_m4a), "-b:a", "128k", str(out_mp3)],
        check=True,
    )

    # Update peaks/activity arrays from new clean vocals for accurate lip-sync & waveform!
    new_meta = dict(meta)
    mono = np.max(np.abs(mix), axis=1)
    frame_s = SR // 48  # 1000 samples
    peaks = [round(float(np.max(mono[i * frame_s : (i + 1) * frame_s])), 4) for i in range(7200)]
    pm = max(peaks) or 1.0
    new_meta["peaks"] = [round(p / pm, 4) for p in peaks]
    new_meta["provenance"] = {
        **meta["provenance"],
        "rebuild": "E001_v2: htdemucs vocal isolation + Krishna formant-shifted male pitch (rubberband + chest EQ) + new Pallavapadu tanpura/bansuri/strings/foley/bell score + EBU R128 -16 LUFS.",
        "source_master_sha256": sha256(out_m4a),
        "review_mp3_sha256": sha256(out_mp3),
        "krishna_pitch_shifts": vinfo["krishna_shifts"],
    }
    (OUT_DIR / "E001.json").write_text(json.dumps(new_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Verify final speaker F0s from vocals_v2 (isolated shifted voices)
    print("KRISHNA SHIFTS:", json.dumps(vinfo["krishna_shifts"], indent=2))
    print("Wrote", out_m4a, out_m4a.stat().st_size, "bytes | sha256:", new_meta["provenance"]["source_master_sha256"])


if __name__ == "__main__":
    main()
