// Deterministic editorial, framing, board, gaze & alignment audit for E001.
import fs from 'node:fs';
import { teluguVisemes, validateAlignment } from '../src/speech.js';

const e = JSON.parse(fs.readFileSync('projects/E001.json', 'utf8'));
const audioMeta = JSON.parse(fs.readFileSync('audio/voices_v3/E001.json', 'utf8'));
const cuts = e.cuts;
const findings = [];
const azDelta = (a, b) => Math.abs((((b - a) % 360) + 540) % 360 - 180);

// 1. Results board invariant: strictly exit sequence (start >= 4800).
const boardEarly = cuts.filter(c => c.board && c.start < 4800);
if (boardEarly.length) findings.push({ sev: 'error', area: 'board', msg: `Board enabled before 4800: ${boardEarly.map(c => c.start)}` });

// 2. Cross-shot orientation flips on consecutive cuts sharing same actor[0] & environment.
const flips = [];
for (let i = 1; i < cuts.length; i++) {
  const p = cuts[i - 1], c = cuts[i];
  const a0 = p.actors?.[0]?.id, a1 = c.actors?.[0]?.id;
  if (a0 && a0 === a1 && p.environment === c.environment && p.camera?.mode !== 'fixed' && c.camera?.mode !== 'fixed') {
    const d = azDelta(p.camera.az ?? 0, c.camera.az ?? 0);
    if (d > 140) flips.push({ from: i - 1, to: i, actor: a0, dAz: Math.round(d) });
  }
}

// 3. Close portrait/face crop audit.
const tightCrops = [];
cuts.forEach((c, i) => {
  if (['portrait', 'face'].includes(c.camera?.mode) && (c.camera?.dist ?? 999) < 350) {
    tightCrops.push({ cut: i, start: c.start, label: c.label, mode: c.camera.mode, dist: c.camera.dist });
  }
});

// 4. Handoff check after Shiva (Cut 07 -> 08 -> 09).
const handoff = [7, 8, 9].map(i => ({
  cut: i, start: cuts[i].start, end: cuts[i].end, label: cuts[i].label,
  actors: (cuts[i].actors || []).map(a => `${a.id}:${a.motion}`),
  az: cuts[i].camera?.az ?? 0, dist: cuts[i].camera?.dist ?? 0,
}));

// 5. Explicit eye direction coverage.
const gazeCuts = cuts.map((c, i) => ({
  cut: i,
  hasGaze: !!(c.keys && Object.keys(c.keys).some(k => k.includes('gaze')))
})).filter(x => x.hasGaze).map(x => x.cut);

// 6. Validate Telugu viseme generation across all 21 dialogue lines in voices_v3/E001.json.
let alignmentOk = 0;
const alignmentIssues = [];
for (let i = 0; i < (audioMeta.dialogue || []).length; i++) {
  const line = audioMeta.dialogue[i];
  const dur = Math.max(0.05, (line.end - line.start) / 48);
  const cues = teluguVisemes(line.text || '', dur);
  const res = validateAlignment(cues, dur);
  if (res.ok) alignmentOk++;
  else alignmentIssues.push({ line: i, issues: res.issues });
}

const report = {
  episode: 'E001',
  cuts: cuts.length,
  duration_frames_48: cuts[cuts.length - 1].end,
  board_early_violations: boardEarly.length,
  orientation_flips_over_140deg: flips,
  tight_portrait_crops_under_350: tightCrops,
  shiva_to_krishna_handoff: handoff,
  explicit_gaze_cuts: gazeCuts,
  dialogue_lines_validated: alignmentOk,
  dialogue_lines_total: (audioMeta.dialogue || []).length,
  alignment_issues: alignmentIssues,
  findings,
  ok: findings.filter(f => f.sev === 'error').length === 0 && alignmentIssues.length === 0,
};
fs.writeFileSync('qa/E001-editorial-audit.json', JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({
  ok: report.ok, cuts: report.cuts, boardEarly: report.board_early_violations,
  flips: flips.length, tightCrops: tightCrops.length, gazeCuts: gazeCuts.length,
  alignment: `${alignmentOk}/${report.dialogue_lines_total}`
}));
if (!report.ok) process.exit(1);
