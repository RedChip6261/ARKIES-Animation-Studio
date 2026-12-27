# ARKIES  /  అదృశ్య అగ్ని  /  02  నల్ల దారం

This private restoration layer connects Ammamma's approved Blender geometry to the original 55-shot Episode 2 sequence and preserves the previous version. It targets a 480 × 854 phone review at 24 fps for 150 seconds with Telugu speech and subtitles. The 108-episode plan remains in the original project. This checkpoint contains the new code, geometry and controls. Rendered frames and voice recordings stay separate.

## Parent assets

Restore E002_480p_Production.zip. Use its directory structure and ARKIES-Animation-Studio commit c8c488129fa2f7dbd448e849f582625f5e4c2b47. Use tools/e002/review_480 as prod and tools/e002/codezero_v6/codezero_v6 as studio/codezero_v6. Keep the private folders and run the parent's checksums. Extract this archive alongside prod and studio as reprise. Use Linux, Python 3.12, Blender 4.3.2, NumPy, SciPy, Pillow, psutil, C++17, FFmpeg with libass and x264, FFprobe and FFplay. Allow at least 8 GiB of disk for temporary files.

The native character hash is in assets/proof.json. An optional recheck uses Ammamma.blend. The extracted mesh and shape key data are included. The original authoring files for bind.py came from Ammamma_Studio.zip in ../final. Ordinary restoration uses the saved binding.

## Resume

Run in a fresh private working copy. Do not launch a duplicate job against the same cache.

```bash
cd reprise
sha256sum --quiet -c SHA256SUMS
export PYTHONPATH=src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 src/restore_take.py --verify-only
python3 src/restore_take.py
```

To verify the native import, append --native /path/to/Ammamma.blend to the first Python command. An already staged job can run python3 src/edition.py --wait while the nine caches are being sampled. The renderer records source digests, atomic frame receipts, per-wave times and a verified repeat build. The distribution filename is E002_Nalla_Daaram_480p.mp4. Inside the isolated build folder the working filename is E002_480p_Review.mp4.

## Quality and continuity

The restored actor uses all 26 native sections and six expression controls. The head, neck, bangles, shoulders, sari, hands, gaze and moving cheek use the shot's world-space poses. Krishna keeps his original geometry. Each frame is shaded in C++ at 600 × 1068 and filtered to the output dimensions. The benchmark is E002_Ammamma_20s.mp4. Its zero-based, end-exclusive ranges are [42,234), [417,489), [558,654) and [867,987).

The original recording for D03 asks for the left hand. The animation uses Krishna's right wrist. Keep this cue out of the mix and captions pending a matched recording of “కుడి చెయ్యి ఇవ్వు బిడ్డా. ముడి సడలకూడదు.” Any dialogue revision requires rebuilding the voice envelope, mouth animation, captions and mix together. The other 16 cues keep their recorded timings. Hands, cloth contact and expressive timing still need artistic review. The speech animation follows audio levels. Phoneme-by-phoneme mouth shapes have not been authored. This version has no publication or master approval.
