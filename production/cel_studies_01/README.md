# Adrishya Agni · CPU cel tests 01

**Failed visual gate.** No new approved or production-ready designs. Existing Krishna and Shiva sheet hashes match the design locks. Their source files were untouched. Compare the [source index](../overnight_master_review/README.md).

|Native study|Visual inspection and required correction|
|---|---|
|[Devadatta](devadatta.jpg)|Uneven beard edge and detached-looking rear hair mass in profile. Strengthen jaw contour.|
|[King](king.jpg)|Hair crosses the crown band in profile. Beard reads as a graphic chin patch. Correct crown fit and cheek transitions.|
|[Dronavarma](dronavarma.jpg)|Weak ear detail, stiff diagonal drape and insufficient separation at the hip. Rework folds and check thumb clearance.|

Each sheet uses four 270×480 body views, three square head studies and one hand detail. The first front hand camera hid the fingers. The revised 115° view separates them but cannot prove grasp or collision clearance. All three show similar stiff wrists, narrow feet and weaker eye and silhouette lines than the approved leads. Missing expression, palette, prop and scale panels. No motion, GLB, new character builds, location renders or storyboard images in this revision.

## Reproduce

Download the relevant existing rig from modelSource in manifest.json. With Blender 4.3.2 CPU and ImageMagick, substitute the local source filename and role ID for this example.

    blender -b king_Native_Review.blend -t 4 -P proof.py -- king
    bash sheet.sh king king

The shader reads ARKIESTint in linear space. Four diffuse bands and a grazing-angle ink mask feed emission. Scene edits are in memory only. No original model is saved over.

## Inventory

Matched 108 original JSON Git blobs against the frame preflight catalog. 1,496 Telugu cues map through CHARACTER_BIBLE.json to 40 speakers plus nonspeaking families. The cast registry calls echo recurring. Its absence from the 34 human profiles plus Chinni and three established designs resolves it provisionally as nonvisual. Four family variants yield 38 visual IDs from 35 roles. Model IDs denote intended identities, not a completed source audit. Null source means unverified here. The 324 place occurrences and 67 prop entries are inventories only. The 30 fps source uses 4,500 frames per episode, equivalent to 3,600 at 24 fps. Keep storyboards gated.
