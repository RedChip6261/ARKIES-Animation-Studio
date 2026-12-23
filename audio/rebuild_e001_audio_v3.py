#!/usr/bin/env python3
"""Rebuild E001_v3 audio:
- Replace Krishna's female-range vocal lines with genuine natural Telugu MALE
  speech via edge-tts (te-IN-MohanNeural), fit cleanly to each cue window with
  mild time-stretch ONLY if needed (no pitch/formant destruction!).
- Keep clean htdemucs-isolated Telugu vocals for Shiva, Guru, Boy, Narrator.
- Keep the brand-new Pallavapadu stereo score, ambience & foley bed (tanpura,
  bansuri, strings, silence on failed test, cloth wipe, heartbeat, temple bell).
Outputs to audio/voices_v3/E001.{m4a,mp3,json}. Preserves original v1 untouched.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import edge_tts
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rebuild_e001_audio as v2  # reuse clean score, ambience, filters & est_f0

ROOT = Path(__file__).resolve().parents[1]
ORIG_JSON = ROOT / "audio" / "voices" / "E001.json"
VOCALS_WAV = Path("/tmp/demucs_e001/htdemucs/E001/vocals.wav")
OUT_DIR = ROOT / "audio" / "voices_v3"
SR = 48000
DUR = 150.0
N = int(SR * DUR)

KRISHNA_VOICE = "te-IN-MohanNeural"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


async def synth_line(text: str, out_mp3: Path, rate: str = "+0%", pitch: str = "-6Hz") -> None:
    comm = edge_tts.Communicate(text, voice=KRISHNA_VOICE, rate=rate, pitch=pitch)
    await comm.save(str(out_mp3))


def decode_trim(mp3_path: Path) -> np.ndarray:
    with tempfile.TemporaryDirectory() as td:
        wav = Path(td) / "decoded.wav"
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y",
                "-i", str(mp3_path), "-ac", "2", "-ar", str(SR),
                "-af", "highpass=f=70,lowpass=f=12500,equalizer=f=160:width_type=o:w=1.1:g=1.4,equalizer=f=3200:width_type=o:w=1.3:g=1.2",
                str(wav),
            ],
            check=True,
        )
        audio, _ = sf.read(wav, dtype="float64", always_2d=True)
    # Trim leading/trailing silence cleanly (-46 dB threshold)
    mono = np.max(np.abs(audio), axis=1)
    idx = np.where(mono > 0.005)[0]
    if len(idx) == 0:
        return audio
    pad_l = min(idx[0], int(0.03 * SR))
    pad_r = min(len(audio) - idx[-1] - 1, int(0.06 * SR))
    return audio[idx[0] - pad_l : idx[-1] + pad_r + 1]


def fit_duration(seg: np.ndarray, max_len: int) -> np.ndarray:
    if len(seg) <= max_len:
        return seg
    ratio = len(seg) / max_len
    # Gentle tempo adjustment only (keeps natural pitch & formants!)
    tempo = min(1.38, ratio * 1.02)
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "in.wav"
        dst = Path(td) / "out.wav"
        sf.write(src, seg, SR, subtype="PCM_24")
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y",
                "-i", str(src), "-af", f"atempo={tempo:.4f}", str(dst),
            ],
            check=True,
        )
        out, _ = sf.read(dst, dtype="float64", always_2d=True)
    return out[:max_len]


def build_v3_vocals(dialogue: list[dict]) -> tuple[np.ndarray, dict]:
    raw, src_sr = sf.read(VOCALS_WAV, dtype="float64", always_2d=True)
    if src_sr != SR:
        raw = resample_poly(raw, 160, 147, axis=0)
    voc = raw[:N].copy() if len(raw) >= N else np.vstack([raw, np.zeros((N - len(raw), 2))])

    # Gate strictly outside non-Krishna dialogue windows so old bleed & old Krishna vanish completely!
    gate = np.zeros(N, dtype="float64")
    pad_s = int(0.14 * SR)
    xf_s = int(0.10 * SR)
    for d in dialogue:
        if d["characterId"] == "krishna":
            continue
        a = max(0, int(d["start"] / 48.0 * SR) - pad_s)
        b = min(N, int(d["end"] / 48.0 * SR) + pad_s)
        gate[a:b] = 1.0
        if a > xf_s:
            gate[a - xf_s : a] = np.maximum(gate[a - xf_s : a], v2.smoothstep(np.linspace(0, 1, xf_s)))
        if b + xf_s < N:
            gate[b : b + xf_s] = np.maximum(gate[b : b + xf_s], v2.smoothstep(np.linspace(1, 0, xf_s)))
    voc *= gate[:, None]
    voc = v2.hp(voc, 75.0, order=2)

    # Match RMS target from Shiva's clean lines so Krishna sits naturally in the same room/level
    shiva_rms_vals = []
    for d in dialogue:
        if d["characterId"] == "shiva":
            a = int(d["start"] / 48.0 * SR)
            b = int(d["end"] / 48.0 * SR)
            shiva_rms_vals.append(float(np.sqrt(np.mean(voc[a:b] ** 2))))
    target_rms = float(np.median(shiva_rms_vals)) if shiva_rms_vals else 0.085

    synth_stats = []
    with tempfile.TemporaryDirectory() as td:
        for idx, d in enumerate(dialogue):
            if d["characterId"] != "krishna":
                continue
            a = int(d["start"] / 48.0 * SR)
            b = int(d["end"] / 48.0 * SR)
            slot_len = b - a
            mp3_path = Path(td) / f"k_{idx}.mp3"
            # Mild natural youthful male tone (-5Hz is super subtle & zero artifact)
            asyncio.run(synth_line(d["text_te"], mp3_path, rate="+2%", pitch="-4Hz"))
            seg = decode_trim(mp3_path)
            raw_dur = len(seg) / SR
            seg = fit_duration(seg, slot_len)
            rms = float(np.sqrt(np.mean(seg ** 2)) + 1e-9)
            seg *= (target_rms * 1.05) / rms
            # Short clean edge fade
            f = min(int(0.025 * SR), len(seg) // 8)
            win = np.ones(len(seg))
            win[:f] = v2.smoothstep(np.linspace(0, 1, f))
            win[-f:] = v2.smoothstep(np.linspace(1, 0, f))
            seg *= win[:, None]
            # Slight subtle early room reflection so Krishna blends naturally with the courtyard
            refl = np.zeros_like(seg)
            ds = int(0.022 * SR)
            if ds < len(seg):
                refl[ds:, 0] += seg[:-ds, 1] * 0.09
                refl[ds:, 1] += seg[:-ds, 0] * 0.09
            seg = seg + v2.lp(refl, 2800.0, order=2)
            # Zero out old slot and center Krishna slightly within slot
            voc[max(0, a - int(0.05 * SR)) : min(N, b + int(0.05 * SR))] = 0.0
            off = max(0, (slot_len - len(seg)) // 2)
            voc[a + off : a + off + len(seg)] += seg
            f0 = v2.est_f0(seg)
            synth_stats.append({
                "idx": idx,
                "voice": KRISHNA_VOICE,
                "slot_s": round(slot_len / SR, 2),
                "raw_s": round(raw_dur, 2),
                "final_s": round(len(seg) / SR, 2),
                "f0_hz": f0,
            })

    # Gentle soft limiter / peak polish
    peak = float(np.max(np.abs(voc)) + 1e-9)
    voc = np.tanh((voc / peak) * 1.35) / math.tanh(1.35) * 0.80
    return voc, {"krishna_tts": synth_stats, "target_rms": round(target_rms, 4)}


def main() -> None:
    if not VOCALS_WAV.is_file():
        raise FileNotFoundError(f"Missing demucs vocals: {VOCALS_WAV}")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = json.loads(ORIG_JSON.read_text(encoding="utf-8"))
    dialogue = meta["dialogue"]

    vocals, vinfo = build_v3_vocals(dialogue)
    bed = v2.build_score_and_ambience()

    # Smooth look-ahead sidechain ducking
    blk = 480
    nb = (N + blk - 1) // blk
    det = np.zeros(nb, dtype="float64")
    for i in range(nb):
        seg = vocals[i * blk : min(N, (i + 1) * blk)]
        rms = float(np.sqrt(np.mean(seg ** 2)))
        det[i] = np.clip((rms - 0.008) / 0.045, 0.0, 1.0)
    env = np.zeros(nb, dtype="float64")
    cur = 0.0
    for i in range(nb):
        pk = float(np.max(det[i : min(nb, i + 6)]))
        cur += (pk - cur) * (0.28 if pk > cur else 0.045)
        env[i] = cur
    duck = 1.0 - 0.62 * np.repeat(env, blk)[:N]
    mix = vocals * 0.94 + bed * duck[:, None] * 0.92

    raw_wav = Path("/tmp/e001_v3_raw.wav")
    sf.write(raw_wav, np.clip(mix, -0.99, 0.99), SR, subtype="PCM_24")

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
    out_mp3 = OUT_DIR / "E001.mp3"
    subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y", "-i", str(out_m4a), "-b:a", "128k", str(out_mp3)],
        check=True,
    )

    new_meta = dict(meta)
    mono = np.max(np.abs(mix), axis=1)
    frame_s = SR // 48
    peaks = [round(float(np.max(mono[i * frame_s : (i + 1) * frame_s])), 4) for i in range(7200)]
    pm = max(peaks) or 1.0
    new_meta["peaks"] = [round(p / pm, 4) for p in peaks]
    new_meta["provenance"] = {
        **meta["provenance"],
        "rebuild": "E001_v3: Krishna replaced with genuine native Telugu male neural TTS (edge-tts te-IN-MohanNeural, zero pitch-shift distortion); Shiva/Guru/Boy/Narrator from clean htdemucs vocals; rebuilt Pallavapadu tanpura/bansuri/strings/foley/bell score; EBU R128 -16 LUFS.",
        "source_master_sha256": sha256(out_m4a),
        "review_mp3_sha256": sha256(out_mp3),
        "krishna_tts": vinfo["krishna_tts"],
    }
    (OUT_DIR / "E001.json").write_text(json.dumps(new_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("KRISHNA V3 TTS:", json.dumps(vinfo["krishna_tts"], indent=2))
    print("Wrote", out_m4a, out_m4a.stat().st_size, "bytes | sha256:", new_meta["provenance"]["source_master_sha256"])


if __name__ == "__main__":
    main()
