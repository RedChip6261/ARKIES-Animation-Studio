// ARKIES Animation Studio — trusted media tool resolution.
// One place decides which FFmpeg / FFprobe executables the pipeline uses, so no
// stage can silently fall back to a missing or unexpected binary.
//
// Lookup order:
//   1. explicit override  ARKIES_FFMPEG / ARKIES_FFPROBE
//   2. project install    tools/bin/ffmpeg, tools/bin/ffprobe  (tools/install-media.sh)
//   3. system PATH
//
// The resolved directory is also prepended to PATH for this process, so helper
// scripts that call "ffmpeg" / "ffprobe" by name use the same trusted build.
import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';

export const ROOT = path.resolve(import.meta.dirname, '..');
export const LOCAL_BIN = path.join(ROOT, 'tools', 'bin');
const SUFFIX = process.platform === 'win32' ? '.exe' : '';

function isExecutable(file) {
  try {
    if (!fs.statSync(file).isFile()) return false;
    fs.accessSync(file, fs.constants.X_OK);
    return true;
  } catch {
    return false;
  }
}

function fromPath(name) {
  for (const dir of (process.env.PATH || '').split(path.delimiter)) {
    if (!dir) continue;
    const candidate = path.join(dir, name + SUFFIX);
    if (isExecutable(candidate)) return candidate;
  }
  return null;
}

function resolve(name, envVar) {
  const override = process.env[envVar];
  if (override) {
    if (!isExecutable(override)) throw new Error(`${envVar} is set to "${override}" but that file is not executable`);
    return override;
  }
  const local = path.join(LOCAL_BIN, name + SUFFIX);
  if (isExecutable(local)) return local;
  return fromPath(name);
}

export const FFMPEG = resolve('ffmpeg', 'ARKIES_FFMPEG');
export const FFPROBE = resolve('ffprobe', 'ARKIES_FFPROBE');

// Keep child processes on the same build.
if (FFMPEG || FFPROBE) {
  const dirs = [...new Set([FFMPEG, FFPROBE].filter(Boolean).map(p => path.dirname(p)))];
  process.env.PATH = dirs.join(path.delimiter) + path.delimiter + (process.env.PATH || '');
}

function firstLine(exe) {
  return execFileSync(exe, ['-hide_banner', '-version'], {encoding: 'utf8'}).split('\n')[0].trim();
}

export function mediaStatus() {
  return {
    ffmpeg: FFMPEG,
    ffprobe: FFPROBE,
    ffmpegVersion: FFMPEG ? firstLine(FFMPEG) : null,
    ffprobeVersion: FFPROBE ? firstLine(FFPROBE) : null,
    localInstall: fs.existsSync(LOCAL_BIN),
  };
}

export function requireMedia() {
  const missing = [];
  if (!FFMPEG) missing.push('ffmpeg');
  if (!FFPROBE) missing.push('ffprobe');
  if (missing.length) {
    throw new Error(
      `${missing.join(' and ')} not found. Run "bash tools/install-media.sh" to install a pinned static build into tools/bin, ` +
      'or set ARKIES_FFMPEG / ARKIES_FFPROBE to a trusted executable.'
    );
  }
  return mediaStatus();
}

export function probe(rel) {
  const full = path.isAbsolute(rel) ? rel : path.join(ROOT, rel);
  if (!fs.existsSync(full)) return null;
  if (!FFPROBE) requireMedia();
  const out = execFileSync(FFPROBE, ['-v', 'error', '-show_entries',
    'format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,pix_fmt,r_frame_rate,nb_frames,sample_rate,channels',
    '-of', 'json', full], {encoding: 'utf8'});
  return JSON.parse(out);
}
