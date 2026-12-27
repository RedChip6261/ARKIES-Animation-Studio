# ARKIES | The Black Thread • E002 • V6

This is a 20-second approval cut. It contains the opening, buttermilk pour, tightening at Krishna's right wrist and later cup handoff. The review file uses 480 distinct native 24 fps frames rendered at 180 × 320, presented at 540 × 960 with burned-in Telugu captions. See [the review log](evidence/QA.md) for the missing actions, image limits and D03 hold. The 3,600-frame episode has no approval or render command here.

## Reproduce the review

Start in a fresh, private working directory. Either extract E002_V6_Checkpoint.zip and change to its studio directory or use tools/e002/codezero_v6 on branch astra/e002-v6-native24-review-r1. Keep the two zip files in the parent directory of studio. A Git checkout also needs the private frame archive from the checkpoint for fast recovery. The source assets and private speech are separate from Git.

Tested on Linux with Python 3.12.16, SQLite FTS5, NumPy 2.3.5, Pillow 13.0.0, psutil 7.2.2, Blender 4.3.2, FFmpeg 7.1.6 with ffprobe, FFplay, libass and libx264. The build uses the matching Noto Sans Telugu Regular font from the system fonts package. Keep Python assertions enabled. CPU rendering uses eight threads on this nine-CPU allocation. Run a single pipeline command at a time in a given workspace.

Verify the native zip against its Library receipt. The staging command preserves identical files and refuses conflicts.

```bash
cd studio
echo '44a072fdd99549e94585f7fed6162ebba57ca008de87f04d3e36d4a4e4e5172a  ../E002_V6_Native.zip' | sha256sum --check
python3 codezero_v6/stage.py ../E002_V6_Native.zip
python3 codezero_v6/production.py
python3 codezero_v6/finish.py spec
python3 codezero_v6/studio.py plan delivery
python3 codezero_v6/verified_frames.py restore ../E002_V6_Frames.zip e2a6402bf5bbe81a9919274685605d79a1e8217f218e002360f5f752239409d6
python3 codezero_v6/studio.py build delivery
python3 codezero_v6/verify_cut.py build/E002_V6_Review.mp4
python3 codezero_v6/playback.py build/E002_V6_Review.mp4
```

The verified restore printed 480 staged frames. If the scene or render keys differ, only matching ranges are eligible. Inspect any unexpected miss before using a slower machine. With the original settings, the rebuilt MP4 had SHA-256 11511118d558b8fddf103f17af10d11c04d63ea471cc3ca961d83b2741982b3e. Other FFmpeg builds may encode differently. The first test restore rebuilt sound, subtitles and the movie without rendering any Blender frames.

## Production entry points

```bash
python3 codezero_v6/studio.py lookup E002_S1_B2 E002_S2_B3
python3 codezero_v6/studio.py plan pour_contact
python3 codezero_v6/studio.py build pour_contact
python3 codezero_v6/arkies.py delivery_spec.json --workers 1 --target delivery
python3 codezero_v6/arkies.py shot_spec.json --target encode --workers 1
```

The first two commands perform bounded retrieval. The third selects the 36 steady contact frames only. The fourth is the measured delivery path on a compiled specification. The fifth keeps an alternate unfiltered presentation in build/review.mp4. The low-level adapter accepts repeated --target options and an explicit --cold to deliberately bypass reuse for the target and ancestors. Omit --workers for the local CPU and memory cap with measured scheduling. Only real rendered work updates timing history. Single-worker measurements cannot establish scaling on another host.

Use trusted local specifications. The local stdio server supplies index, retrieve and batch only. The separate connected Code_Zero MCP holds concise cross-session checkpoints. The studio selector uses exact beat keys and a local SQLite index, rebuilt when the 972-record ledger changes. It resolves each protected render range before sending the task graph to Runtime.execute. No outside process receives voice data through those lookups.

## Sources and dependency boundaries

- The immutable corrected delta is Library libfile_e10030fe4de081918b5d8e00bbccc23b, SHA-256 bd530ae1e808186558120e1fb3e21e7311bc5a136459e72a2ed808950b3268c3. The original V6 adapter is libfile_bd92cd4b9c70819182977562edc31360. Native assets are in libfile_37bb24f1f000819188469fcf296e6a0d. The MP4 is libfile_1e21f23150bc8191a639d28499ac6315. Matched poses are in libfile_e7ac6e348864819197beeb3cde3436bf.
- The opening performance and seated cloth are in opening.blend. The supplied Pour source covers frames 1–26 and 63–96. The revised pour_contact.blend contributes frames 27–62. Thread uses the unchanged native 25–120 range. The revised cup.blend supplies 18–89. Recovery assets, exported hashes and source provenance are in evidence. Studio registry identifiers preserve the original 108 scripts and 41 cast identities.
- Blender dependency scans list linked and external media. Appended data such as the historical Lakshmi library reference is embedded in the scene file. Hashing the complete file conservatively includes rig, mesh, cloth, lights, camera, animation, set and prop edits. A touch that changes no bytes retains the key. Frame IDs, settings, source scripts, seed, supported Blender version, OCIO and Blender system-data selection participate in keys. Unresolved links disable reuse downstream. The normal studio entry stops to resolve them.
- Every frame has a validated PNG and SHA-256 receipt. Staging is keyed by task and dependencies. Complete directories publish by atomic symlink replacement. Other layers use temporary files and atomic rename. Failed builds leave the last complete output accessible. Older generations remain available. The runtime executes using local locks and a SQLite ledger.
- Audio and captions are separate parents of the encoder. An edited SRT source changes captions and delivery only. Dialogue timing and PCM also feed the opening. The wrapper refuses changed cues until the facial curves and pinned hashes are deliberately rebaked. The existing two original clips are the only speech in this review. Keep the D03 recording with the wrong hand out of all exports.

## Evidence and repeatable measurements

```bash
python3 codezero_v6/check_studio.py
python3 codezero_v6/resilience.py
python3 codezero_v6/retrieval_measure.py
python3 codezero_v6/compare.py 3
python3 codezero_v6/full_compare.py ../E002_V6_Frames.zip e2a6402bf5bbe81a9919274685605d79a1e8217f218e002360f5f752239409d6
python3 codezero_v6/charts.py ../E002_V6_Benchmarks.html
```

Run measurements in a scratch copy with no competing render. compare.py resumes completed trials from evidence/trials.json. To collect fresh observations, move that ledger aside in the scratch copy before running. full_compare.py performs one additional replay and one punctuation edit with all 480 frames, in disposable copies. The supplied original frame guard evaluates the scene before checking the existing file. V6 checks receipts before starting Blender. Both implementations receive the same stills, font, timing and encoder. The short runs time two different close-ups and the full tests time two revisions of a rendered movie. File staging and the final equivalence comparisons occur outside the timing windows.

The offline report includes raw output hashes. CPU and I/O counters include child processes. RSS sampling can double count shared memory. The initial mini-test was rejected when an unkeyed pose reset on render. Automatic line wrapping also hid an initial subtitle change. The measured tests use a keyed edit and visible punctuation, with explicit assertions about which frames must change. The adapter's historical synthetic results are excluded. There is no verified V1 comparison, billed-token measurement or weekly allowance estimate.

The checkpoint also preserves the 108-episode story archive and registry input records. Rebuild the registry only in a fresh scratch copy after staging the canonical episode.

```bash
python3 codezero_v6/registry.py ../plan/Adrishya_Agni_108_Episodes_2m30s_Production.zip ../plan/records
```

The optional compact timing chart runs with Matplotlib.

```bash
python3 codezero_v6/summary_chart.py ../E002_V6_Timing.png
```

In the 15 paired small trials, original elapsed time totalled 170.746 s and V6 took 101.308 s, a 1.69× speedup. The fresh-render median was 2.7% slower with V6. Two separate one-off full-review checks measured 223.349 s versus 0.419 s for unchanged output and 263.977 s versus 11.433 s for a caption-only edit. They are measurements of work on existing frames. No final-quality production speedup is inferred.
