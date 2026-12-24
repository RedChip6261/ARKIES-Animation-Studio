#!/usr/bin/env node
// Bundle the cast geometry proof so it can run in a WebGL2 page.
//
// The page is driven by the chat's browser tools: see docs/CAST.md. This script
// only builds the bundle and prints what the page must do with it.
//
// Usage: node tools/build_cast_proof.mjs
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';

const ROOT = path.resolve(import.meta.dirname, '..');
const out = path.join(ROOT, 'production/cast/proof.bundle.js');

execFileSync(path.join(ROOT, 'node_modules/.bin/esbuild'), [
  path.join(ROOT, 'tools/cast_proof/entry.js'),
  '--bundle', '--format=iife', '--target=es2020',
  `--outfile=${out}`, '--log-level=warning',
], {stdio: 'inherit'});

const bytes = fs.statSync(out).size;
console.log(`wrote production/cast/proof.bundle.js (${bytes} bytes)`);
console.log('Next: load production/cast/anatomy.json identities, inject the bundle into a WebGL2 page with <div id="proof">, wait for window.__castProof.status.ready, save window.__castProof.dataUrl as qa/cast/cast-geometry-proof.png.');
