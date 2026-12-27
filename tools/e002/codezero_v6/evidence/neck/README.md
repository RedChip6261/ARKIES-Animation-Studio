# E002 • Opening cervical and response pass

The source input is the unmodified corrected 216-frame opening from the December 26 native delta. The repair script operates on a fresh load, retains the original camera and source dialogue keys, and saves to a new file. Do not write to the input path. These invocation notes describe the original diagnostic directory. In the checkpoint, scripts live in repairs/neck and the reviewed opening.blend already includes the subsequent seated correction. Run diagnostics in a scratch directory using a separate copy of the original delta.

```
blender -b --factory-startup ../base/sources/*Opening*.blend -t 3 --python-exit-code 1 -P repair_opening.py -- opening.blend
blender -b --factory-startup opening.blend -t 3 --python-exit-code 1 -P channels.py -P local_audit.py -- after.json
blender -b --factory-startup ../base/sources/*Opening*.blend -t 3 --python-exit-code 1 -P local_audit.py -- before.json
blender -b --factory-startup ../base/sources/*Opening*.blend -t 3 --python-exit-code 1 -P render.py -- A
blender -b --factory-startup opening.blend -t 3 --python-exit-code 1 -P render.py -- B
bash proof.sh
```

The comparison camera is a frozen copy of the authored frame 94 camera, including lens. This tests three acting poses under the same view. The candidate saved for review retains the animated original camera and uses external PCM as the VSE is disabled. All three diagnostics use Cycles CPU at 240 × 426 and five samples, which leaves visible grain. Source frame 1 is a listening rest, not a bind-pose reset.

Both head bones previously carried the entire turn over a stationary neck. The repair distributes local cervical twist, compensating at the skull and preserving both armature joints. Two original-motion controls hold the blouse and saree support geometry at the solver’s original deformation while the jaw and nape blend toward the new pose. Krishna’s upper neck now blends into the head influence. His existing separate mesh components remain separate. He lowers his eyes into his reply and then reestablishes gaze. Ammamma’s lift through the question and restrained nod after his answer use the original body and face. Speech keys, audio, timing, hands and prop animation are preserved.

The local audit counts intersections on a fixed rest-space crop of Ammamma’s neck and estimates edge strain from the RMS log ratio of evaluated edge length to rest length in that crop. These checks do not certify the entire costume, actor collision profile or individual lip shapes. The per-frame channel table measures the existing jaw controls, not phoneme identity. Production approval requires playback.

Across all 216 frames the neck rotation step peaks at 0.375° on Ammamma and 0.274° on Krishna. The existing jaw controls first exceed 0.03 at frames 20 and 132, respectively. The original PCM begins at sample 35,200 for D01 and 260,800 for D02 within the 48 kHz opening. Measured from those clip starts to the corresponding frame starts, the offsets are 58.3 ms and 25.0 ms. These offsets include silence in the source clips.

Frames 1, 50, 94, 128 and 199 returned zero local nonadjacent neck intersections and zero local neck intersections with the blouse or saree. Mean sampled log strain on Ammamma’s neck decreased from 0.13983 to 0.13210. Skeletal head-to-neck distance remained under 0.001 mm for both actors at those samples. Earlier trial solves introduced blouse contacts and were excluded. Global garment contacts and outside-camera motion require separate evaluation.
