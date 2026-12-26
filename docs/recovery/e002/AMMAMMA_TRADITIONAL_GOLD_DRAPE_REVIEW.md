# Ammamma traditional gold-bordered drape — static review

## User correction

The user rejected the prior plain-green continuous dress-like C12 candidate
(`c66f54ffddd007682defe7198a9bee54112ccc22`). They liked the old gold border
of `e11a795f77f0e4a7a48657a3332029bd20706584`; only the glued-looking
diagonal line, pointed knot and awkward transition around 05 CHEST TO HIP /
06 HEM AND PLEATS needed correction. Preserve the traditional recognizably
wrapped saree, her actor identity, maroon blouse, palette and fabric border.
Do not replace her, alter Krishna, voice, story, environment or animate her
yet.

## Actual corrected construction

The single connected visible cloth shell is anchored by forty shared
side-waist tuck edges, relocated from C12's large front dress-like seam.
The upper length turns from rear/right waist around the hip in a rounded
cross-section, then crosses the chest and shoulder. It overlays the lower
wrap as actual layered 3D fabric with natural folds and shade; not an image
overlay, and no long gold diagonal extending to the lower hem. The gold
woven pallu edge, end panel and lower hem pattern are restored. No separate
dangling pointed connector, and no arbitrary removal of textile borders.

The original rectangular inner tucked length remains occluded/unmodeled;
this is a connected **visible surface** with genuine shared topology, not
a certified whole rectangular cloth simulation. The original face/body,
blouse, rig, story and approved Krishna remain unchanged.

## Actual iteration and defect diagnosis

1. Traditional1 restored the edge and a side tuck, but enormous spikes at the
   acute tuck fold. Modifier isolation established Blender Solidify's
   even-offset/miter operation as the culprit in this pose: mesh max Z
   jumped from 1.294 to 1.546 m only after thickness. Replaced miter extrusion
   with regular constant textile thickness; did not disable collision.
2. Traditional2 removed spikes, but the pointed bib-like tip still risked
   repeating the customer's complaint.
3. Traditional3 lengthened and curved the side arc, creating a broad gentle
   gold border from side waist to shoulder instead of a pointed knot or
   stripe down the leg. Inspected all native views including exact 05/06.
4. Traditional4 adjusts only the side anchor's depth/position. Front shape
   and restored border are unchanged. A small natural shaded opening remains
   underneath the loose side/rear drape. Do not claim that all dynamic cloth
   contacts are solved from this static result.

Character sheet and matched previous gold design 05/06 before/after were
rendered from actual production staging at native 270 x 480, not drawn or
painted. Static source-stage audit recorded in
`AMMAMMA_TRADITIONAL_GOLD_DRAPE_QA.json`.

## Next gate

Static character approval only. No motion, hand changes, voice changes,
full episode, high-resolution production or publication. After user
explicitly approves design, perform actual low-resolution bend/reach/sit,
foot and hand-contact diagnostics (user has flagged hand penetration), fix
any failures. D03 corrected voice cue and separate cinematic benchmark
approval remain prerequisites for final render. Main and previous rejected
branches preserved.

Actual final frozen-production neutral result: one connected visible shell,
9,881 vertices, 9,600 quads; all 40 shared waist-tuck edges present; zero
nonmanifold edges; zero saree/full skin and blouse/full skin triangle overlap
pairs; 46 blouse/saree pairs occur in the layered/tuck garment check and
remain a neutral-pose contact limitation. The static views have no long
thickness spikes. Dynamic and self-contact validation remain outstanding.
