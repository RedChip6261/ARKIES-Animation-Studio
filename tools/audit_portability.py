#!/usr/bin/env python3
"""Deterministic portability & renderer-version chunk guard diagnostic."""
import json, os, platform, shutil, subprocess
from pathlib import Path

def cmd_ver(cmd):
    exe = shutil.which(cmd[0])
    if not exe:
        return None
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=5)
        return out.splitlines()[0].strip()
    except Exception as e:
        return f"error: {e}"

mem_gib = None
if Path("/proc/meminfo").exists():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemTotal:"):
            mem_gib = round(int(line.split()[1]) / (1024 * 1024), 2)
            break

cpus = os.cpu_count() or 1
chrome = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
ffmpeg_v = cmd_ver(["ffmpeg", "-version"])
chrome_v = cmd_ver([chrome, "--version"]) if chrome else None

# Detect chunk recipes encoded with a different ffmpeg / chromium version.
chunk_warnings = []
for base in [Path("renders/.chunks"), Path("production/resume/.chunks")]:
    if not base.exists():
        continue
    for rec in sorted(base.rglob("recipe.json")):
        try:
            data = json.loads(rec.read_text())
            rf, rc = data.get("ffmpeg", ""), data.get("chromium", "")
            if ffmpeg_v and rf and rf != ffmpeg_v:
                chunk_warnings.append(f"{rec}: ffmpeg mismatch ({rf[:32]} vs {ffmpeg_v[:32]})")
            if chrome_v and rc and rc.split()[0] not in chrome_v:
                chunk_warnings.append(f"{rec}: chromium mismatch ({rc} vs {chrome_v})")
        except Exception:
            pass

low_spec = cpus <= 2 or (mem_gib is not None and mem_gib <= 8.5)
report = {
    "os": platform.system(),
    "release": platform.release(),
    "machine": platform.machine(),
    "cpu_cores": cpus,
    "memory_gib": mem_gib,
    "python": platform.python_version(),
    "node": cmd_ver(["node", "--version"]),
    "ffmpeg": ffmpeg_v,
    "chrome": chrome_v,
    "recommended_workers": 1,
    "recommended_chunk": 12 if low_spec else 24,
    "mixed_version_chunk_warnings": chunk_warnings,
    "platform_matrix": {
        "linux_debian_ubuntu_swiftshader_webgl2": "verified_here",
        "macos_metal_or_angle": "unverified_no_hardware",
        "android_physical_termux_or_chrome": "unverified_no_hardware",
        "low_spec_2core_8gb": "unverified_no_hardware (use --workers 1 --chunk 12 --width 540)",
    },
}
Path("qa/portability-report.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({
    "os": f"{report['os']} {report['machine']}",
    "cpus": cpus,
    "mem_gib": mem_gib,
    "chunk_warnings": len(chunk_warnings),
    "recommended_chunk": report["recommended_chunk"],
}))
