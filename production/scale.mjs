// ARKIES metric scale board (Phase 2).
//
// One drawing, one scale, one unit: metres. Every bar is drawn at
// PX_PER_METER, so a 1.757 m actor is literally 1.757 m tall on the board.
// No figure is drawn as a body — a bar and a number stand for each height, so
// nothing pretends to be approved character art.
import fs from 'node:fs';
import path from 'node:path';
import {SCALE_REFERENCES, UNIT_SYSTEM} from './units.mjs';
import {buildCharacterSheets} from './characters.mjs';

export const PX_PER_METER = 62;
const GROUND_Y = 700;
const WIDTH = 1560;
const HEIGHT = 830;
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function text(x, y, s, {size = 13, fill = '#d9d5e6', weight = 400, anchor = 'start', rotate = 0} = {}) {
  const rot = rotate ? ` transform="rotate(${rotate} ${x} ${y})"` : '';
  return `<text x="${x}" y="${y}" font-family="Manrope, Helvetica, Arial, sans-serif" font-size="${size}" font-weight="${weight}" fill="${fill}" text-anchor="${anchor}"${rot}>${esc(s)}</text>`;
}

function bar(x, width, meters, {fill = '#ffbf77', opacity = 1, label = '', sub = '', turned = false} = {}) {
  const h = meters * PX_PER_METER;
  const y = GROUND_Y - h;
  const parts = [
    `<rect x="${x}" y="${y.toFixed(1)}" width="${width}" height="${h.toFixed(1)}" fill="${fill}" opacity="${opacity}" stroke="#191926" stroke-width="1"/>`,
    turned
      ? text(x + width / 2 + 3, GROUND_Y + 16, label, {size: 10, anchor: 'end', fill: '#fff1dd', rotate: -55})
      : text(x + width / 2, GROUND_Y + 20, label, {size: 12, anchor: 'middle', fill: '#fff1dd'}),
  ];
  if (sub && !turned) parts.push(text(x + width / 2, GROUND_Y + 36, sub, {size: 10, anchor: 'middle', fill: '#8fd0c8'}));
  parts.push(text(x + width / 2, y - 6, `${meters.toFixed(2)} m`, {size: 10, anchor: 'middle', fill: '#fff1dd', weight: 600}));
  return parts.join('\n');
}

export function buildScaleBoard() {
  const characters = buildCharacterSheets();
  const refs = SCALE_REFERENCES;

  // Every identity that owns a mesh is on the board, in build order.
  const actors = characters.characters.map((c, i) => ({
    id: c.rigId,
    label: c.label,
    heightM: c.heightM,
    basis: c.heightBasis,
    approval: c.approval,
    geometryHash: c.geometryHash,
    x: 70 + i * 50,
  }));

  const objects = [
    {id: 'door', label: 'Door opening', heightM: refs.door, kind: 'height'},
    {id: 'plinth', label: 'Stone plinth', heightM: refs.plinth, kind: 'height'},
    {id: 'lintel', label: 'Mandapa lintel', heightM: refs.mandapaLintel, kind: 'height'},
    {id: 'tamarind', label: 'Courtyard tamarind', heightM: refs.courtyardTamarind, kind: 'height'},
    {id: 'banyan', label: 'Temple banyan', heightM: refs.templeBanyan, kind: 'height'},
  ];

  const objectBars = objects.map((o, i) =>
    bar(820 + i * 132, 96, o.heightM, {fill: '#7aa0b7', opacity: 0.85, label: o.label, sub: o.kind}));

  const gridLines = [];
  for (let m = 0; m <= 11; m++) {
    const y = GROUND_Y - m * PX_PER_METER;
    const major = m % 5 === 0;
    gridLines.push(`<line x1="48" y1="${y}" x2="${WIDTH - 60}" y2="${y}" stroke="${major ? '#5d5876' : '#33303f'}" stroke-width="${major ? 1.4 : 0.7}"/>`);
    gridLines.push(text(WIDTH - 54, y + 4, `${m} m`, {size: 11, fill: major ? '#fff1dd' : '#9a95ad'}));
  }

  const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="${WIDTH}" height="${HEIGHT}" viewBox="0 0 ${WIDTH} ${HEIGHT}" role="img" aria-label="ARKIES metric scale board">
<rect width="${WIDTH}" height="${HEIGHT}" fill="#191926"/>
<rect x="40" y="33" width="7" height="12" fill="#ffbf77"/>
${text(58, 46, 'ARKIES ANIMATION STUDIO     /     ADRISHYA AGNI     /     METRIC SCALE BOARD', {size: 12, fill: '#ffbf77', weight: 600})}
${text(40, 92, 'One metre grid. Every bar is drawn at true metric scale.', {size: 24, fill: '#fff1dd', weight: 600})}
${text(40, 118, `${PX_PER_METER} px = 1 m     /     Y up     /     actor origin at the sole     /     metres from production/units.mjs`, {size: 12, fill: '#bdbacb'})}
${gridLines.join('\n')}
${text(70, 148, 'CAST — one own mesh per identity (measured, top of head)', {size: 13, fill: '#bdbacb', weight: 600})}
${text(820, 148, 'SET REFERENCES (production/units.mjs SCALE_REFERENCES)', {size: 13, fill: '#bdbacb', weight: 600})}
${actors.map(a => bar(a.x, 36, a.heightM, {
  fill: a.id === 'krishna' ? '#ffbf77' : '#c8a06a',
  opacity: a.approval === 'approved' ? 1 : 0.78,
  label: a.label,
  sub: a.approval === 'approved' ? 'approved' : 'designed',
  turned: true,
})).join('\n')}
${objectBars.join('\n')}
<line x1="40" y1="${GROUND_Y}" x2="${WIDTH - 40}" y2="${GROUND_Y}" stroke="#fff1dd" stroke-width="2"/>
${text(40, 772, 'Each height is measured on that identity\'s own generated mesh. No identity is another identity scaled or morphed.', {size: 11, fill: '#bdbacb'})}
${text(40, 794, 'Approved: Krishna only. All other designs are proposed and stay unapproved in the registry.', {size: 11, fill: '#e0a05a'})}
${text(40, 816, 'Not on this board: the Sunforge terrace has no landmark bounds table, so its extent stays pending.', {size: 11, fill: '#8fd0c8'})}
</svg>
`;

  const report = {
    generatedBy: 'production/scale.mjs',
    unitSystem: UNIT_SYSTEM,
    pxPerMeter: PX_PER_METER,
    gridStepM: 1,
    actors,
    setReferences: objects.map(o => ({...o, source: 'production/units.mjs SCALE_REFERENCES'})),
    pending: ['Sunforge terrace: no landmark bounds table in src/places.js build().'],
    limits: [
      'Actor heights derive from the approved master mesh and the authoring scale, not from a printed model.',
      'Set reference sizes are the published SCALE_REFERENCES values, not fresh field measurements.',
      'No approval is claimed for any non-Krishna design.',
    ],
  };
  return {report, svg};
}
