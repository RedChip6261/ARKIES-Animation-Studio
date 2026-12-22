#!/usr/bin/env python3
"""Unified CLI for ARKIES Code_Zero context optimization, caching, QA, and recovery."""
from __future__ import annotations

import argparse
import glob
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402

ROOT = db.ROOT
CTX_DIR = db.CTX_DIR
CHECKPOINT_MD = CTX_DIR / "CHECKPOINT.md"
SESSION_JSON = CTX_DIR / "SESSION_STATE.json"

NOISE_RE = re.compile(
    r"^(npm notice|npm warn|added \d+ package|\(Reading database|Preparing to unpack|Unpacking |Setting up |\s*$)"
)
ERROR_RE = re.compile(r"(error|fail|exception|traceback|assert|modulenotfound|valueerror|typeerror|rejected|mismatch)", re.I)


def git_info() -> tuple[str, str, list[str]]:
    def run(args: list[str]) -> str:
        try:
            return subprocess.check_output(args, cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        except Exception:
            return "unknown"

    sha = run(["git", "rev-parse", "--short", "HEAD"])
    branch = run(["git", "branch", "--show-current"])
    dirty_raw = run(["git", "status", "--porcelain"])
    dirty = [ln for ln in dirty_raw.splitlines() if ln.strip()]
    return branch, sha, dirty


def expand_inputs(patterns: list[str]) -> list[Path]:
    out: list[Path] = []
    seen: set[Path] = set()
    for pat in patterns:
        matches = glob.glob(str(ROOT / pat), recursive=True)
        for m in sorted(matches):
            p = Path(m)
            if p.is_file() and p not in seen:
                seen.add(p)
                out.append(p)
    return out


def fingerprint_cmd(cmd: list[str], inputs: list[Path]) -> str:
    parts = ["CMD:" + " ".join(cmd)]
    for p in inputs:
        rel = p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else str(p)
        parts.append(f"{rel}:{db.sha256_file(p)}")
    return db.sha256_bytes("\n".join(parts).encode("utf-8"))


def filter_output(raw: str, exit_code: int, max_lines: int = 18) -> str:
    lines = [ln.rstrip() for ln in raw.splitlines() if not NOISE_RE.match(ln)]
    if not lines:
        return f"exit={exit_code} (no output)"
    if exit_code == 0:
        # Keep concise key lines: summary JSON, OK/pass/verified lines, or tail
        picks = [
            ln for ln in lines
            if any(k in ln for k in ("Verified", "Ran ", "OK", "pass", "PASS", "valid", "failures", "issues", "variants", "Review flags", "ARKIES Studio", "Review range", "errors"))
        ]
        selected = picks[-max_lines:] if picks else lines[-min(8, max_lines):]
    else:
        err_lines = [ln for ln in lines if ERROR_RE.search(ln)]
        selected = err_lines[-max_lines:] if err_lines else lines[-max_lines:]
    text = "\n".join(selected)
    if len(text) > 1800:
        text = text[-1800:]
    return text


def run_cached(
    key: str,
    cmd: list[str],
    input_patterns: list[str],
    kind: str = "cmd",
    force: bool = False,
) -> dict:
    inputs = expand_inputs(input_patterns)
    fp = fingerprint_cmd(cmd, inputs)
    con = db.connect()
    row = con.execute("SELECT * FROM cache WHERE key=?", (key,)).fetchone()
    if row and row["fingerprint"] == fp and not force:
        summary = row["summary"]
        with con:
            db.log_metric(
                con,
                "exec_cache",
                key,
                row["raw_bytes"],
                len(summary.encode("utf-8")),
                cache_hit=True,
                duration_ms=1.0,
                notes=f"exit={row['exit_code']} inputs={len(inputs)}",
            )
        con.close()
        return {
            "key": key,
            "cache_hit": True,
            "exit_code": row["exit_code"],
            "raw_bytes": row["raw_bytes"],
            "summary_bytes": row["summary_bytes"],
            "duration_ms": 0.0,
            "saved_ms": row["duration_ms"],
            "summary": summary,
        }

    t0 = time.monotonic()
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    dt = (time.monotonic() - t0) * 1000
    raw = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    raw_bytes = len(raw.encode("utf-8"))
    summary = filter_output(raw, proc.returncode)
    sum_bytes = len(summary.encode("utf-8"))
    with con:
        con.execute(
            """INSERT OR REPLACE INTO cache(key, kind, fingerprint, exit_code, raw_bytes, summary_bytes, duration_ms, summary, created_at)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (key, kind, fp, proc.returncode, raw_bytes, sum_bytes, round(dt, 1), summary, time.time()),
        )
        db.log_metric(
            con,
            "exec",
            key,
            raw_bytes,
            sum_bytes,
            cache_hit=False,
            duration_ms=dt,
            notes=f"exit={proc.returncode} inputs={len(inputs)}",
        )
    con.close()
    return {
        "key": key,
        "cache_hit": False,
        "exit_code": proc.returncode,
        "raw_bytes": raw_bytes,
        "summary_bytes": sum_bytes,
        "duration_ms": round(dt, 1),
        "saved_ms": 0.0,
        "summary": summary,
    }


QA_SUITE = [
    ("release", ["python3", "tools/verify_release.py"], ["SHA256SUMS", "tools/verify_release.py"]),
    ("py_tests", ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"], ["tests/*.py", "tools/*.py", "tools/ctx/*.py"]),
    ("core_test", ["node", "tools/test.mjs"], ["src/*.js", "studio/*.js", "projects/E001.json", "tools/test.mjs"]),
    ("char_test", ["node", "tools/character_test.mjs"], ["src/*.js", "tools/character_test.mjs"]),
    ("perf_audit", ["node", "tools/performance-audit.mjs"], ["src/*.js", "tools/performance-audit.mjs"]),
    ("contact_audit", ["node", "tools/contact-audit.mjs"], ["src/*.js", "tools/contact-audit.mjs"]),
    ("writing_audit", ["node", "tools/writing-audit.mjs"], ["src/*.js", "tools/writing-audit.mjs"]),
    ("grasp_audit", ["node", "tools/grasp-audit.mjs"], ["src/*.js", "tools/grasp-audit.mjs"]),
    ("e001_motion", ["node", "tools/episode-motion-audit.mjs"], ["src/*.js", "projects/E001.json", "tools/episode-motion-audit.mjs"]),
    ("seam_audit", ["node", "tools/seam-audit.mjs", "projects/E001.json", "/tmp/ctx_seam.json"], ["src/*.js", "projects/E001.json", "tools/seam-audit.mjs"]),
]


def cmd_qa(force: bool = False, include_release: bool = False) -> int:
    results = []
    overall = 0
    raw_sum = out_sum = hits = 0
    total_ms = saved_ms = 0.0
    for key, cmd, inputs in QA_SUITE:
        if key == "release" and not include_release:
            continue
        r = run_cached(f"qa:{key}", cmd, inputs, kind="qa", force=force)
        results.append(r)
        raw_sum += r["raw_bytes"]
        out_sum += r["summary_bytes"]
        hits += 1 if r["cache_hit"] else 0
        total_ms += r["duration_ms"]
        saved_ms += r["saved_ms"]
        if r["exit_code"] != 0:
            overall = 1
        tag = "HIT " if r["cache_hit"] else "RUN "
        status = "PASS" if r["exit_code"] == 0 else f"FAIL({r['exit_code']})"
        print(f"[{tag}] {key:14s} {status:8s} raw={r['raw_bytes']:5d}B out={r['summary_bytes']:4d}B {r['duration_ms']:6.1f}ms")
        if r["exit_code"] != 0:
            print("  " + r["summary"].replace("\n", "\n  "))
    red = (1 - out_sum / raw_sum) * 100 if raw_sum else 0.0
    print(f"QA total: {'PASS' if overall == 0 else 'FAIL'} | {len(results)} checks | cache={hits}/{len(results)} | raw={raw_sum}B -> out={out_sum}B ({red:.1f}% filtered) | run={total_ms:.0f}ms saved~{saved_ms:.0f}ms")
    return overall


def cmd_checkpoint(title: str, next_action: str, status: str = "completed", verification: str = "") -> dict:
    branch, sha, dirty = git_info()
    con = db.connect()
    now = time.time()
    with con:
        con.execute(
            """INSERT INTO milestones(ts, commit_sha, branch, title, status, verification, next_action)
               VALUES (?,?,?,?,?,?,?)""",
            (now, sha, branch, title, status, verification, next_action),
        )
        con.execute("INSERT OR REPLACE INTO state(key, value, updated_at) VALUES (?,?,?)", ("branch", branch, now))
        con.execute("INSERT OR REPLACE INTO state(key, value, updated_at) VALUES (?,?,?)", ("head", sha, now))
        con.execute("INSERT OR REPLACE INTO state(key, value, updated_at) VALUES (?,?,?)", ("next_action", next_action, now))
        con.execute("INSERT OR REPLACE INTO state(key, value, updated_at) VALUES (?,?,?)", ("dirty_count", str(len(dirty)), now))
    decisions = [dict(r) for r in con.execute("SELECT topic, decision, status FROM decisions WHERE status='active' ORDER BY id DESC LIMIT 8")]
    issues = [dict(r) for r in con.execute("SELECT id, severity, owner, summary, file_ref, status FROM issues WHERE status='open' ORDER BY id DESC LIMIT 12")]
    milestones = [dict(r) for r in con.execute("SELECT commit_sha, branch, title, status, verification, next_action FROM milestones ORDER BY id DESC LIMIT 6")]
    cache_rows = con.execute("SELECT COUNT(*) AS n FROM cache").fetchone()["n"]
    files_n = con.execute("SELECT COUNT(*) AS n FROM files").fetchone()["n"]
    chunks_n = con.execute("SELECT COUNT(*) AS n FROM chunks").fetchone()["n"]
    con.close()

    CTX_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)),
        "branch": branch,
        "head": sha,
        "dirty_files": dirty[:20],
        "index": {"files": files_n, "chunks": chunks_n, "cache_entries": cache_rows},
        "latest_milestone": milestones[0] if milestones else None,
        "next_action": next_action,
        "open_issues": issues,
        "active_decisions": decisions,
    }
    SESSION_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# ARKIES Code_Zero Checkpoint",
        f"- **Updated:** {payload['updated_at']}",
        f"- **Branch / HEAD:** `{branch}` @ `{sha}` ({len(dirty)} dirty)",
        f"- **Index:** {files_n} files, {chunks_n} FTS5 chunks, {cache_rows} cache entries",
        f"- **Latest milestone:** [{status}] {title}" + (f" — {verification}" if verification else ""),
        f"- **Next action:** {next_action}",
        "",
        "## Open Issues",
    ]
    for it in issues:
        ref = f" (`{it['file_ref']}`)" if it["file_ref"] else ""
        md_lines.append(f"- [#{it['id']} {it['severity']}/{it['owner']}] {it['summary']}{ref}")
    if not issues:
        md_lines.append("- None")
    md_lines += ["", "## Active Decisions"]
    for d in decisions:
        md_lines.append(f"- **{d['topic']}:** {d['decision']}")
    if not decisions:
        md_lines.append("- None")
    md_lines += ["", "## Recent Milestones"]
    for m in milestones:
        md_lines.append(f"- `{m['commit_sha']}` [{m['status']}] {m['title']}")
    CHECKPOINT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return payload


def cmd_resume() -> None:
    if CHECKPOINT_MD.is_file():
        text = CHECKPOINT_MD.read_text(encoding="utf-8")
        print(text.rstrip())
        return
    branch, sha, dirty = git_info()
    print(f"branch={branch} head={sha} dirty={len(dirty)} (no checkpoint yet — run `checkpoint`)")


def cmd_metrics() -> dict:
    con = db.connect()
    rows = con.execute(
        """SELECT op, COUNT(*) AS calls,
                  SUM(raw_bytes) AS raw_b,
                  SUM(out_bytes) AS out_b,
                  SUM(est_raw_tokens) AS est_raw_t,
                  SUM(est_out_tokens) AS est_out_t,
                  SUM(cache_hit) AS hits,
                  AVG(duration_ms) AS avg_ms
           FROM metrics GROUP BY op ORDER BY op"""
    ).fetchall()
    totals = con.execute(
        """SELECT COUNT(*) AS calls, SUM(raw_bytes) AS raw_b, SUM(out_bytes) AS out_b,
                  SUM(est_raw_tokens) AS est_raw_t, SUM(est_out_tokens) AS est_out_t,
                  SUM(cache_hit) AS hits
           FROM metrics"""
    ).fetchone()
    db_bytes = db.DB_PATH.stat().st_size if db.DB_PATH.exists() else 0
    con.close()
    raw_t = totals["raw_b"] or 0
    out_t = totals["out_b"] or 0
    reduction = (1 - out_t / raw_t) * 100 if raw_t else 0.0
    summary = {
        "note": "est_tokens uses chars/4 heuristic for relative tracking only; actual billing tokens are not exposed locally.",
        "db_bytes": db_bytes,
        "total_calls": totals["calls"] or 0,
        "total_raw_bytes": raw_t,
        "total_out_bytes": out_t,
        "byte_reduction_pct": round(reduction, 1),
        "est_raw_tokens": totals["est_raw_t"] or 0,
        "est_out_tokens": totals["est_out_t"] or 0,
        "cache_hit_rate_pct": round(100 * (totals["hits"] or 0) / (totals["calls"] or 1), 1),
        "by_op": [dict(r) for r in rows],
    }
    print(f"DB: {db_bytes/1024:.1f} KiB | Calls: {summary['total_calls']} | Cache hits: {summary['cache_hit_rate_pct']}%")
    print(f"Bytes: {raw_t} -> {out_t} ({reduction:.1f}% reduction) | Est. tokens (chars/4): {summary['est_raw_tokens']} -> {summary['est_out_tokens']}")
    for r in rows:
        pct = (1 - (r["out_b"] or 0) / (r["raw_b"] or 1)) * 100 if r["raw_b"] else 0.0
        print(f"  {r['op']:11s} calls={r['calls']:2d} hits={r['hits']:2d} raw={r['raw_b']:7d}B out={r['out_b']:6d}B red={pct:5.1f}% avg={r['avg_ms']:6.1f}ms")
    return summary


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("index", help="Incremental SHA-256 SQLite FTS5 reindex")

    pf = sub.add_parser("find", help="Search FTS5 index and return compact matches")
    pf.add_argument("query")
    pf.add_argument("--kind")
    pf.add_argument("--limit", type=int, default=6)

    pg = sub.add_parser("get", help="Retrieve only a specific symbol or line range")
    pg.add_argument("path")
    pg.add_argument("target")

    pe = sub.add_parser("exec", help="Run command with SHA-256 caching and output filtering")
    pe.add_argument("--key", required=True)
    pe.add_argument("--inputs", nargs="*", default=[])
    pe.add_argument("--force", action="store_true")
    pe.add_argument("argv", nargs=argparse.REMAINDER)

    pq = sub.add_parser("qa", help="Run deterministic local QA suite with SHA-256 caching")
    pq.add_argument("--force", action="store_true")
    pq.add_argument("--include-release", action="store_true", help="Also verify immutable v1.2.0 SHA256SUMS")

    pc = sub.add_parser("checkpoint", help="Record persistent milestone checkpoint")
    pc.add_argument("--title", required=True)
    pc.add_argument("--next", required=True)
    pc.add_argument("--status", default="completed")
    pc.add_argument("--verification", default="")

    sub.add_parser("resume", help="Print compact session bootstrap (<2 KB)")

    pd = sub.add_parser("decide", help="Log an architectural decision")
    pd.add_argument("--topic", required=True)
    pd.add_argument("--decision", required=True)
    pd.add_argument("--rationale", default="")

    pi = sub.add_parser("issue", help="Log or resolve an issue")
    pi.add_argument("--severity", default="medium")
    pi.add_argument("--owner", default="rig")
    pi.add_argument("--summary", required=True)
    pi.add_argument("--file", default="")
    pi.add_argument("--status", default="open")

    pr = sub.add_parser("resolve-issue", help="Mark an issue resolved by ID")
    pr.add_argument("id", type=int)

    sub.add_parser("metrics", help="Show measured context/cache/output metrics")

    args = p.parse_args()

    if args.cmd == "index":
        res = db.reindex()
        print(json.dumps(res))
        return 0
    if args.cmd == "find":
        res = db.search(args.query, kind=args.kind, limit=args.limit)
        print(f"{res['hits']} hits | files={res['raw_files_bytes']}B -> out={res['returned_bytes']}B | {res['duration_ms']}ms")
        for r in res["results"]:
            print(f"  {r['path']}:{r['lines']} [{r['kind']}] {r['symbol']} ({r['chunk_bytes']}/{r['file_bytes']}B)")
            print(f"    {r['snippet']}")
        return 0
    if args.cmd == "get":
        res = db.get_section(args.path, args.target)
        print(f"# {res['path']}:{res['lines']} {res['symbol']} ({res['out_bytes']}/{res['file_bytes']}B)")
        print(res["content"])
        return 0
    if args.cmd == "exec":
        argv = args.argv[1:] if args.argv and args.argv[0] == "--" else args.argv
        if not argv:
            p.error("exec requires a command after --")
        res = run_cached(args.key, argv, args.inputs, force=args.force)
        tag = "HIT" if res["cache_hit"] else "RUN"
        print(f"[{tag}] {res['key']} exit={res['exit_code']} raw={res['raw_bytes']}B out={res['summary_bytes']}B {res['duration_ms']}ms")
        print(res["summary"])
        return res["exit_code"]
    if args.cmd == "qa":
        return cmd_qa(force=args.force, include_release=args.include_release)
    if args.cmd == "checkpoint":
        payload = cmd_checkpoint(args.title, args.next, args.status, args.verification)
        print(f"Checkpointed {payload['branch']}@{payload['head']} -> {CHECKPOINT_MD.relative_to(ROOT)}")
        return 0
    if args.cmd == "resume":
        cmd_resume()
        return 0
    if args.cmd == "decide":
        con = db.connect()
        with con:
            con.execute("INSERT INTO decisions(ts, topic, decision, rationale) VALUES (?,?,?,?)", (time.time(), args.topic, args.decision, args.rationale))
        con.close()
        print(f"Logged decision: {args.topic}")
        return 0
    if args.cmd == "issue":
        con = db.connect()
        with con:
            cur = con.execute(
                "INSERT INTO issues(ts, severity, owner, summary, file_ref, status) VALUES (?,?,?,?,?,?)",
                (time.time(), args.severity, args.owner, args.summary, args.file, args.status),
            )
        con.close()
        print(f"Logged issue #{cur.lastrowid}: [{args.severity}/{args.owner}] {args.summary}")
        return 0
    if args.cmd == "resolve-issue":
        con = db.connect()
        with con:
            con.execute("UPDATE issues SET status='resolved' WHERE id=?", (args.id,))
        con.close()
        print(f"Resolved issue #{args.id}")
        return 0
    if args.cmd == "metrics":
        cmd_metrics()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
