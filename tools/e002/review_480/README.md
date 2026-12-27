# ARKIES • E002 • నల్ల దారం

This is the full-length 480 × 854, 24 fps review of The Black Thread. The 1080 × 1920 master is still gated. All source assets are separate from this code-only branch. The previous 20-second benchmark and the series plan are unchanged.

## Resume from the private checkpoint

1. In a fresh, private directory, extract E002_480p_Production.zip. Verify its SHA256SUMS file before adding code. Never merge private media into a public checkout.
2. Copy this folder, tools/e002/review_480, into prod and the sibling tools/e002/codezero_v6/codezero_v6 directory into studio/codezero_v6. Use the commit pinned in the checkpoint. Keep the supplied studio/source, studio/registry and prod subfolders. The earlier E002_V6_Checkpoint.zip retains the full underlying 108 scripts and their registry inputs.
3. Use Linux with Blender 4.3.2, Python 3.12, NumPy, SciPy, Pillow, psutil, SQLite FTS5, a C++17 compiler, FFmpeg with libass and x264, FFprobe and FFplay. Use the supplied Telugu font. Allow at least 7 GiB for scratch files and never run two builds against the same cache.

From the root of that private directory run the following.

```bash
cd prod
python3 src/recover.py --verify-only
python3 src/recover.py --workers 4
python3 src/verify.py play
```

The normal build compiles the CPU renderer, samples Blender with script auto-execution disabled and resumes the final V6 edit. It validates native hashes, closes dependencies, creates 55 picture tasks and 5 finishing tasks, then checks the encoded stream. Use --cached only with intact local geometry caches. A resumed run with the original point caches hit 60 of 60 tasks. Use --qa to repeat media verification on a cache hit. The native inputs, render path and machine characteristics can affect the final bytes. Receipt checks prove identity within a run.

## Production layers

The private checkpoint carries the saved performance in assets/response.blend, source geometry, skin weights, palette metadata, a dry speech track, caption text and frame-level checks. Source material corresponds to nine Blender files. The pipeline samples 1,298 evaluated poses, using denser samples for contact. It evaluates intermediate positions in 3D before shading each of the 3,600 output frames at delivery resolution. The CPU renderer is a review path with a reduced shader, shadow and hair model. It does not reproduce a full Cycles lighting pass.

- cache_native.py and open_response.py evaluate the immutable actors and props. response.py records how the saved reaction action was authored. Run that authoring script only in a scratch copy based on the corrected opening.
- first.py, second.py, handoff.py and third.py cover the continuous frame range. The edit replaces a single tear shot and three individual inserts. arm.py and bridge.py use weighted two-link arm solves and rigid vessel transforms. The stool, cup, portrait and lamp remain distinct meshes. No character image cutouts are used.
- speech.py is the original cue extraction tool and requires the private voice sources. Normal recovery uses the already measured PCM and subtitle inputs. The unused D03 recording names the left hand. The right wrist remains canonical. Do not publish a new D03 until its recording, timing, captions and mouth action agree.
- edit.py, revise.py and recover.py build the shot graph. draw.py writes hash receipts before atomic publication. Keep the staged 3D caches out of Git. The image cache is local. A fresh restore rebuilds it from the native inputs.
- ledger.py selectively retrieves all nine E002 beats. With the full original story archive at input/Adrishya_Agni_108_Episodes_2m30s_Production.zip it also compares all 108 source digests. The studio batch was checked against that archive during production.
- measure.py records wall time, process-tree CPU, largest process RSS, OS I/O, faults, context switches, tasks, hashes and frames. Its original assembly comparison expects the initial cut specs. The pickup comparison reruns the corrected edit from the same cached project. Preserve measured evidence before rerunning a benchmark.

## Review gates

D03 is omitted from speech and captions. Ambience, fabric, pouring, pottery, stove and pulse are original sound effects. There is no score. The pickup, wrist, cup, lid and hair are art-directed contacts. Full surface clearance is unproven. The seated dhoti and sari still need collision review. The camera enters during the sit and the separate work-set-aside gesture remains abbreviated. The environment and hand shading are simplified. Lip motion includes envelope-driven shapes, with phoneme-level work still open. Keep all inherited failed or pending mesh checks open until a new all-frame test supersedes them.
