#!/usr/bin/env node
// Emit the anatomy data the render proofs need, so the browser bundle can be
// built without the Node-only profile reader.
//
// Usage: node tools/cast_anatomy_json.mjs
import fs from 'node:fs';
import path from 'node:path';
import {CAST} from '../production/cast/profiles.mjs';

const ROOT = path.resolve(import.meta.dirname, '..');
const OUT = path.join(ROOT, 'production/cast/anatomy.json');

// Review colours are editorial, not final wardrobe renders.
const REVIEW_COLOR = {
  krishna: '#4a5f9e', shiva: '#8a5a3c', tata: '#6d7484', lakshmi: '#3f7a5c',
  ila: '#5c86a8', guru: '#a98a55', boy: '#5f7d55', student: '#8a4f3f',
  karthik: '#c8b07a', kalanemi: '#3a3550', vishakha: '#7a6a86',
  devadatta: '#9a7b4a', dronavarma: '#7d6a52', chinni: '#b4703a',
};

const identities = CAST.filter((c) => c.anatomy).map((c) => ({
  id: c.id,
  name: c.name,
  category: c.category,
  designHeightM: c.anatomy.heightM,
  color: REVIEW_COLOR[c.id] ?? '#8a8598',
  anatomy: c.anatomy,
}));

fs.writeFileSync(OUT, JSON.stringify({generatedBy: 'tools/cast_anatomy_json.mjs', identities}, null, 1) + '\n');
console.log(`wrote production/cast/anatomy.json (${identities.length} identities)`);
