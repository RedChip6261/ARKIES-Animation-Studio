#!/usr/bin/env node
// CLI: build and check the independent cast model records.
// Usage: node tools/cast_models.mjs [--write]
import {buildCastReport, writeCastReport} from '../production/cast/models.mjs';

const WRITE = process.argv.includes('--write');
const report = buildCastReport();

if (WRITE) {
  const rel = writeCastReport(report);
  console.log(`wrote ${rel}`);
}

console.log(JSON.stringify({
  identities: report.identities,
  built: report.built,
  pending: report.pendingAnatomy,
  problems: report.checks.problems.length,
  next: report.nextInOrder,
}, null, 1));

for (const m of report.models) {
  console.log(`${m.id.padEnd(12)} ${String(m.vertices).padStart(6)} v  ${m.bounds.height.toFixed(3)} m  ${m.bounds.width.toFixed(3)} wide  ${m.hash}`);
}

if (!report.checks.passed) {
  console.error('Cast model checks failed:');
  for (const p of report.checks.problems) console.error(' - ' + p);
  process.exitCode = 1;
}
