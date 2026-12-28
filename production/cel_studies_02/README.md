# Adrishya Agni · Native cast studies 02

**No new approvals.** [Cast register](manifest.json) · [SHA-256 and GLB checks](checks.json) · [Private GLB archive](https://chatgpt.com/library?file_id=libfile_24742d5790c48191921d8aaa0f891414&account_id=personal) (owner access required, downloaded again and matched by SHA-256).

21 existing Blender rigs with new CPU cel materials and 168 native views. The King scalp was inset locally under the crown band. Earlier approved lead sources remain unchanged. All images inspected as contact sheets. Similar youth hair, rigid arms, weak ear detail and hand contrast remain below the lead designs. The cards show centimetres estimated from world bounds, colours sampled from the render, four 216×384 views, three neutral portraits and a hand. They lack expression and prop panels. No motion clearance or animation approval. Null sources are unresolved. Echo remains nonvisual pending resolution of the older recurring category.

|Native scene|Study|Assessment|
|---|---|---|
|[tata](r2/tata.blend)|[Sheet](r2/tata.jpg)|technical review only. Check shoulder bundle contact and eyelid asymmetry.|
|[ila](r2/ila.blend)|[Sheet](r2/ila.jpg)|failed art gate. Hanging accessory appears disconnected. Check saree overlap and braid.|
|[guru](r2/guru.blend)|[Sheet](r2/guru.jpg)|technical review only. Check topknot attachment and cloth.|
|[boy](r2/boy.blend)|[Sheet](r2/boy.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[student](r2/student.blend)|[Sheet](r2/student.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[karthik](r2/karthik.blend)|[Sheet](r2/karthik.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[devadatta](r2/devadatta.blend)|[Sheet](r2/devadatta.jpg)|failed art gate. Rear hair mass and jaw beard need sculpting.|
|[dronavarma](r2/dronavarma.blend)|[Sheet](r2/dronavarma.jpg)|failed art gate. Drape too stiff. Ear line weak.|
|[villager](r2/villager.blend)|[Sheet](r2/villager.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[child](r2/child.blend)|[Sheet](r2/child.jpg)|technical review only. Hand closeup needs tighter framing.|
|[messenger](r2/messenger.blend)|[Sheet](r2/messenger.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[delegate](r2/delegate.blend)|[Sheet](r2/delegate.jpg)|technical review only. Hand merges with robe. Verify wrap layers.|
|[scribe](r2/scribe.blend)|[Sheet](r2/scribe.jpg)|technical review only. Check pouch clearance.|
|[king](r2/king.blend)|[Sheet](r2/king.jpg)|failed art gate. Crown stripe clear in revised profile. Beard still too graphic.|
|[wind_master](r2/wind_master.blend)|[Sheet](r2/wind_master.jpg)|technical review only. Review beard and drape intersections.|
|[attendant](r2/attendant.blend)|[Sheet](r2/attendant.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[competitor](r2/competitor.blend)|[Sheet](r2/competitor.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[traveller](r2/traveller.blend)|[Sheet](r2/traveller.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[karthik_follower](r2/karthik_follower.blend)|[Sheet](r2/karthik_follower.jpg)|technical review only. Check finger spacing and similar hair silhouettes.|
|[spy](r2/spy.blend)|[Sheet](r2/spy.jpg)|technical review only. Hood obscures ear.|
|[lakshmi](https://chatgpt.com/library?file_id=libfile_7f71b659198481919b0d260946dd7d57&account_id=personal)|[Sheet](r2/lakshmi.jpg)|Technical review only. Rear pallu stands off the back. Verify hip and hand clearance in motion.|

Ammamma has a separate private archive including the native scene, rigged GLB and sheet. Matched original SHA-256 before loading. Rejected empty frames from the old camera. A fresh camera produced the eight views. No garment reconstruction or grip validation claimed. The GLB was exported before the camera change, without cameras.

## Reproduction

Blender 4.3.2, CPU Cycles. Open a saved scene and render the three-quarter view. To regenerate cards from upstream originals, place the existing rigs as ID.blend in this directory (Devadatta uses dev.blend). Use the targeted adult revision for King, Devadatta and Dronavarma and the expression rig archives for Ila and Tata. Create r2 before running. Work in a fresh checkout with no saved outputs in r2. V6 deletes output targets on cache miss.

    python run.py king devadatta dronavarma delegate guru scribe spy wind_master
    python young.py karthik child student karthik_follower competitor boy traveller villager attendant messenger
    python elders.py ila tata
    python qa.py
    blender -b -t 3 --python-exit-code 1 -P export.py -- r2/*.blend
    python check.py
    blender -b amm/Ammamma.blend -t 4 -P lakshmi.py -- lakshmi
    python qa.py
    blender -b -t 3 -P export_lakshmi.py -- r2/lakshmi.blend
    python check_lakshmi.py

GLBs contain skin bindings and vertex colours. Procedural Blender ink and lighting stay in the native scenes. For the optional Three.js viewer, extract the archive and serve it with python -m http.server. The viewer requires network access for Three.js r180 and has not been browser tested. No motion tests, place or prop revisions or storyboard images included.

