#!/usr/bin/env node
// Write the Phase 2 review sheets: character sheets, metric scale board and
// world / location sheets, as JSON plus a human-readable browser page.
//
// Nothing here decides an approval. Every page repeats the real state, and a
// pending measurement is printed as pending.
//
// Usage: node tools/sheets.mjs [--write]
import fs from 'node:fs';
import path from 'node:path';
import {buildCharacterSheets} from '../production/characters.mjs';
import {buildScaleBoard, PX_PER_METER} from '../production/scale.mjs';
import {buildLocationSheets} from '../production/world.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const WRITE = process.argv.includes('--write');
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const characters = buildCharacterSheets();
const board = buildScaleBoard();
const locations = buildLocationSheets();

const page = (title, body) => `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(title)}</title>
<style>
:root{color-scheme:dark}
body{margin:0;background:#191926;color:#e9e5f2;font:15px/1.55 Manrope,Helvetica,Arial,sans-serif;padding:32px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:36px 0 10px;color:#fff1dd}
p.sub{color:#bdbacb;margin:0 0 20px;font-size:13px}
table{border-collapse:collapse;width:100%;margin:8px 0 20px;font-size:13px}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid #33303f;vertical-align:top}
th{color:#ffbf77;font-weight:600;white-space:nowrap}
.warn{color:#e0a05a}.ok{color:#8fd0c8}.muted{color:#8b879c}
.card{border:1px solid #3a3648;border-radius:10px;padding:14px 16px;margin:12px 0;background:#201d2b}
.card h3{margin:0 0 6px;font-size:15px;color:#fff1dd}
.sw{display:inline-block;width:16px;height:16px;border-radius:3px;margin-right:5px;border:1px solid #191926;vertical-align:-3px}
img{max-width:100%;border-radius:8px;border:1px solid #3a3648;background:#0f0e17}
ul{margin:6px 0 0 18px;padding:0}code{background:#2a2637;padding:1px 5px;border-radius:4px;font-size:12px}
</style></head><body>
${body}
</body></html>
`;

const charRows = characters.characters.map((c) => `<tr>
<td><strong>${esc(c.label)}</strong><br><span class="muted">${esc(c.id)}</span></td>
<td>${c.heightM.toFixed(3)} m<br><span class="muted">${esc(c.meshId)}</span><br><span class="muted">${esc(c.geometryHash)}</span></td>
<td>${c.designTargetM ? `${c.designTargetM.toFixed(2)} m<br><span class="${Math.abs(c.designDeltaM) > 0.05 ? 'warn' : 'ok'}">${c.designDeltaM > 0 ? '+' : ''}${c.designDeltaM.toFixed(3)} m vs design</span>` : '<span class="muted">no target</span>'}</td>
<td class="${c.approval === 'approved' ? 'ok' : 'warn'}">${esc(c.approval)}<br><span class="muted">${esc(c.status)}</span></td>
<td>${c.palette ? Object.entries(c.palette).map(([k, v]) => `<span class="sw" style="background:${esc(v)}" title="${esc(k)} ${esc(v)}"></span>`).join('') : '<span class="warn">no wardrobe colours authored</span>'}</td>
</tr>`).join('\n');

const pendingRows = characters.pending.slice(0, 30).map((p) => `<tr><td>${esc(p.label)}</td><td class="muted">${esc(p.id)}</td><td class="warn">${esc(p.reason)}</td></tr>`).join('\n');

const locRows = locations.locations.map((l) => `<tr>
<td><strong>${esc(l.label)}</strong><br><span class="muted">${esc(l.id)}</span></td>
<td>${l.meters ? `<strong>${l.meters.width} × ${l.meters.depth} m</strong><br><span class="muted">height ${l.meters.height} m · ${l.landmarkCount} landmarks</span>` : `<span class="warn">${esc(l.metersPending)}</span>`}</td>
<td>${l.landmarks.slice(0, 5).map((x) => `${esc(x.name)}<br><span class="muted">${x.height} m tall, ${x.width} m wide</span>`).join('<hr style="border:0;border-top:1px solid #33303f;margin:5px 0">') || '<span class="muted">none</span>'}</td>
<td>${l.scenes.length}<br><span class="muted">${esc(l.subzones.join(', '))}</span></td>
</tr>`).join('\n');

const firstLocations = locations.locations.filter((l) => ['terrace', 'courtyard', 'home', 'gurukul'].includes(l.id.split(':')[1]));
const firstCards = firstLocations.map((l) => `<div class="card">
<h3>${esc(l.label)} <span class="muted">${esc(l.id)}</span></h3>
${l.biblePlace ? `<p class="sub">${esc(l.biblePlace.name)} — ${esc(l.biblePlace.look)}</p><p class="sub">Palette: ${esc(l.biblePlace.palette)} · Camera: ${esc(l.biblePlace.camera)}</p>` : ''}
${l.meters
    ? `<p><strong>${l.meters.width} × ${l.meters.depth} m</strong> footprint, height ${l.meters.height} m. ${esc(l.actorClearance)}</p>
<p class="muted">${esc(l.meters.basis)}</p>
<ul>${l.landmarks.map((x) => `<li>${esc(x.name)} — ${x.height} m tall, ${x.width} m wide, ${x.depth} m deep (top ${x.topM} m)</li>`).join('')}</ul>`
    : `<p class="warn">${esc(l.metersPending)}</p>`}
<p class="muted">Scenes: ${l.scenes.length ? esc(l.scenes.join(', ')) : 'none mapped'} · Props: ${l.props.length ? esc(l.props.join(', ')) : 'none'}</p>
</div>`).join('\n');

const charactersHtml = page('ARKIES · Character sheets', `
<h1>Character sheets</h1>
<p class="sub">Master model ${esc(characters.masterModel)} · measured height ${characters.masterHeightM} m · ${characters.sheets} renderable · ${characters.approved} approved · ${characters.rolesWithoutModel} roles without a model</p>
<p class="sub">Every height comes from the approved GLB accessors, or from that master times the authoring scale in <code>src/cast.js</code>. No height is estimated by eye.</p>
<table><thead><tr><th>Character</th><th>Height</th><th>Bible target</th><th>Approval</th><th>Palette</th></tr></thead><tbody>
${charRows}
</tbody></table>
<h2>Turnaround sheets</h2>
${characters.characters.map((c) => `<div class="card"><h3>${esc(c.label)} <span class="muted">${esc(c.referenceSheet)}</span></h3>${c.referencePresent ? `<img src="../../${esc(c.referenceSheet)}" alt="${esc(c.label)} turnaround">` : `<p class="warn">Sheet image missing on disk.</p>`}</div>`).join('\n')}
<h2>Roles with no model (${characters.pending.length})</h2>
<table><thead><tr><th>Role</th><th>Id</th><th>Reason</th></tr></thead><tbody>${pendingRows || '<tr><td colspan="3" class="muted">none</td></tr>'}</tbody></table>
`);

const locationsHtml = page('ARKIES · World and location sheets', `
<h1>World and location sheets</h1>
<p class="sub">${locations.measured} sets measured · ${locations.measuredLandmarks} landmarks · ${locations.pending} pending</p>
${firstCards}
<h2>All authored sets</h2>
<table><thead><tr><th>Set</th><th>Measured extent</th><th>Tallest landmarks</th><th>Scenes</th></tr></thead><tbody>
${locRows}
</tbody></table>
<h2>Limits</h2><ul>${locations.limits.map((l) => `<li>${esc(l)}</li>`).join('')}</ul>
`);

const indexHtml = page('ARKIES V2.1 · Phase 2 review', `
<h1>ARKIES V2.1 — Phase 2 review</h1>
<p class="sub">Character sheets, metric scale board, world and location sheets. Generated from the repository, not retyped.</p>
<div class="card"><h3>Metric scale board</h3><p class="sub">One metre grid at ${PX_PER_METER} px per metre. Bars, not bodies.</p>
<img src="scale-board.svg" alt="metric scale board"></div>
<ul>
<li><a href="characters.html">Character sheets</a> — ${characters.sheets} renderable, ${characters.pending.length} roles pending.</li>
<li><a href="locations.html">World and location sheets</a> — ${locations.measured} measured sets, ${locations.pending} pending.</li>
<li><a href="scale-board.json">scale-board.json</a>, <a href="characters.json">characters.json</a>, <a href="locations.json">locations.json</a></li>
</ul>
`);

const files = {
  'production/characters/characters.json': JSON.stringify(characters, null, 1) + '\n',
  'production/characters/characters.html': charactersHtml,
  'production/scale/scale-board.json': JSON.stringify(board.report, null, 1) + '\n',
  'production/scale/scale-board.svg': board.svg,
  'production/world/locations.json': JSON.stringify(locations, null, 1) + '\n',
  'production/world/locations.html': locationsHtml,
  'production/phase2/index.html': indexHtml,
};

if (WRITE) {
  for (const [rel, body] of Object.entries(files)) {
    const full = path.join(ROOT, rel);
    fs.mkdirSync(path.dirname(full), {recursive: true});
    fs.writeFileSync(full, body);
    console.log(`wrote ${rel} (${body.length} bytes)`);
  }
} else {
  console.log(Object.keys(files).map((f) => `would write ${f}`).join('\n'));
}

console.log(JSON.stringify({
  characters: characters.sheets,
  approved: characters.approved,
  rolesPending: characters.pending.length,
  masterHeightM: characters.masterHeightM,
  locationsMeasured: locations.measured,
  locationsPending: locations.pending,
  boardActors: board.report.actors.length,
}, null, 1));
