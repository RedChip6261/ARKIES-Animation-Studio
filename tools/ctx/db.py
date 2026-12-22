"""ARKIES Code_Zero SQLite FTS5 index, chunker, cache, and persistent state store."""
from __future__ import annotations

import ast
import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[2]
CTX_DIR = ROOT / "production" / "context"
DB_PATH = CTX_DIR / "arkies_index.db"

INCLUDE_ROOTS = (
    "src",
    "studio",
    "tools",
    "tests",
    "docs",
    "projects",
    "story",
    ".agent",
)
INCLUDE_ROOT_FILES = (
    "MASTER_PROMPT.md",
    "PROJECT_STATE.md",
    "NEXT_TASKS.md",
    "KNOWN_ISSUES.md",
    "ARCHITECTURE.md",
    "CHANGELOG.md",
    "README.md",
    "SUNFORGE.md",
    "QA_REPORT_DEV_RESUME.md",
    "CHARACTER_BIBLE.json",
    "WORLD_BIBLE.json",
    "EPISODE_INDEX.json",
    "QA_REPORT.json",
    "package.json",
)
ALLOWED_EXTS = {".js", ".mjs", ".py", ".sh", ".md", ".json", ".css", ".html", ".txt"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".chunks", "renders", "vendor", "baseline", "audio", "samples"}
MAX_FILE_BYTES = 512_000  # skip bundled single-file HTML builds / massive logs

SCHEMA = """
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;

CREATE TABLE IF NOT EXISTS files (
    path TEXT PRIMARY KEY,
    sha256 TEXT NOT NULL,
    bytes INTEGER NOT NULL,
    lines INTEGER NOT NULL,
    kind TEXT NOT NULL,
    mtime REAL NOT NULL,
    indexed_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    path TEXT NOT NULL,
    kind TEXT NOT NULL,
    symbol TEXT NOT NULL,
    start_line INTEGER NOT NULL,
    end_line INTEGER NOT NULL,
    sha256 TEXT NOT NULL,
    content TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_path ON chunks(path);
CREATE INDEX IF NOT EXISTS idx_chunks_symbol ON chunks(symbol);

CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
    symbol,
    path,
    kind,
    content,
    content='chunks',
    content_rowid='id',
    tokenize='porter unicode61'
);

CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
    INSERT INTO chunks_fts(rowid, symbol, path, kind, content)
    VALUES (new.id, new.symbol, new.path, new.kind, new.content);
END;

CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
    INSERT INTO chunks_fts(chunks_fts, rowid, symbol, path, kind, content)
    VALUES ('delete', old.id, old.symbol, old.path, old.kind, old.content);
END;

CREATE TABLE IF NOT EXISTS cache (
    key TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    fingerprint TEXT NOT NULL,
    exit_code INTEGER NOT NULL,
    raw_bytes INTEGER NOT NULL,
    summary_bytes INTEGER NOT NULL,
    duration_ms REAL NOT NULL,
    summary TEXT NOT NULL,
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    op TEXT NOT NULL,
    target TEXT NOT NULL,
    raw_bytes INTEGER NOT NULL,
    out_bytes INTEGER NOT NULL,
    est_raw_tokens INTEGER NOT NULL,
    est_out_tokens INTEGER NOT NULL,
    cache_hit INTEGER NOT NULL,
    duration_ms REAL NOT NULL,
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS milestones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    commit_sha TEXT NOT NULL,
    branch TEXT NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL,
    verification TEXT NOT NULL,
    next_action TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    topic TEXT NOT NULL,
    decision TEXT NOT NULL,
    rationale TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts REAL NOT NULL,
    severity TEXT NOT NULL,
    owner TEXT NOT NULL,
    summary TEXT NOT NULL,
    file_ref TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'open'
);
"""


def est_tokens(num_bytes: int) -> int:
    """Rough chars/4 heuristic for relative tracking only (not billing tokens)."""
    return max(1, round(num_bytes / 4)) if num_bytes > 0 else 0


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def classify(rel: str) -> str:
    if rel.startswith("src/"):
        return "engine"
    if rel.startswith("studio/"):
        return "studio"
    if rel.startswith("tools/ctx/"):
        return "ctx"
    if rel.startswith("tools/"):
        return "tool"
    if rel.startswith("tests/"):
        return "test"
    if rel.startswith("story/") or rel.endswith("BIBLE.json") or rel == "EPISODE_INDEX.json":
        return "canon"
    if rel.startswith("projects/"):
        return "project"
    if rel.startswith("docs/") or rel.startswith(".agent/") or rel.endswith(".md"):
        return "doc"
    return "config"


def iter_index_files(root: Path = ROOT) -> Iterable[Path]:
    seen: set[Path] = set()
    for name in INCLUDE_ROOT_FILES:
        p = root / name
        if p.is_file() and p.stat().st_size <= MAX_FILE_BYTES:
            seen.add(p)
            yield p
    for top in INCLUDE_ROOTS:
        base = root / top
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p in seen:
                continue
            rel_parts = p.relative_to(root).parts
            if any(part in SKIP_DIRS for part in rel_parts):
                continue
            if p.suffix.lower() not in ALLOWED_EXTS:
                continue
            if p.name.endswith("_capture.html") or p.name.endswith("_initial.html"):
                continue
            if p.stat().st_size > MAX_FILE_BYTES:
                continue
            seen.add(p)
            yield p


def _chunk_python(text: str) -> list[tuple[str, int, int, str]]:
    lines = text.splitlines()
    if not lines:
        return []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return _chunk_windows(text, "module")
    out: list[tuple[str, int, int, str]] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            start = node.lineno
            end = getattr(node, "end_lineno", start)
            snippet = "\n".join(lines[start - 1 : end])
            out.append((node.name, start, end, snippet))
    if not out:
        return _chunk_windows(text, "module")
    return out


JS_DECL_RE = re.compile(
    r"^\s*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function\*?\s+([A-Za-z_$][\w$]*)|class\s+([A-Za-z_$][\w$]*)|const\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z_$][\w$]*)\s*=>)"
)


def _chunk_js(text: str) -> list[tuple[str, int, int, str]]:
    lines = text.splitlines()
    if not lines:
        return []
    starts: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        m = JS_DECL_RE.match(line)
        if m:
            sym = m.group(1) or m.group(2) or m.group(3)
            # Only capture top-level / shallow declarations to avoid nested helpers cluttering index
            if len(line) - len(line.lstrip(" \t")) <= 2:
                starts.append((idx, sym))
    if not starts:
        return _chunk_windows(text, "file")
    out: list[tuple[str, int, int, str]] = []
    if starts[0][0] > 0:
        header = "\n".join(lines[: starts[0][0]]).strip()
        if header:
            out.append(("imports_header", 1, starts[0][0], "\n".join(lines[: starts[0][0]])))
    for i, (start_idx, sym) in enumerate(starts):
        end_idx = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        chunk = "\n".join(lines[start_idx:end_idx])
        if len(chunk) > 8000:
            # Sub-window unusually large functions while retaining symbol name
            for w_start in range(start_idx, end_idx, 120):
                w_end = min(end_idx, w_start + 120)
                part = f"{sym}@{w_start+1}"
                out.append((part, w_start + 1, w_end, "\n".join(lines[w_start:w_end])))
        else:
            out.append((sym, start_idx + 1, end_idx, chunk))
    return out


MD_HEAD_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")


def _chunk_md(text: str) -> list[tuple[str, int, int, str]]:
    lines = text.splitlines()
    if not lines:
        return []
    starts: list[tuple[int, str]] = []
    for idx, line in enumerate(lines):
        m = MD_HEAD_RE.match(line)
        if m:
            starts.append((idx, m.group(2).strip()[:80]))
    if not starts:
        return _chunk_windows(text, "document")
    out: list[tuple[str, int, int, str]] = []
    if starts[0][0] > 0:
        pre = "\n".join(lines[: starts[0][0]]).strip()
        if pre:
            out.append(("preamble", 1, starts[0][0], "\n".join(lines[: starts[0][0]])))
    for i, (s, title) in enumerate(starts):
        e = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        out.append((title, s + 1, e, "\n".join(lines[s:e])))
    return out


def _chunk_json(rel: str, text: str) -> list[tuple[str, int, int, str]]:
    lines = text.splitlines()
    if rel == "projects/E001.json":
        try:
            data = json.loads(text)
            cuts = data.get("cuts", [])
            out: list[tuple[str, int, int, str]] = []
            for idx, cut in enumerate(cuts):
                lbl = cut.get("label") or f"cut_{idx}"
                sym = f"cut_{idx:02d}:{lbl}"
                body = json.dumps(cut, ensure_ascii=False, indent=2)
                # Approximate line number in formatted file by searching start tick
                start_line = 1
                needle = f'"start": {cut["start"]}'
                for ln, line in enumerate(lines, 1):
                    if needle in line:
                        start_line = max(1, ln - 1)
                        break
                end_line = min(len(lines), start_line + body.count("\n") + 1)
                out.append((sym, start_line, end_line, body))
            return out
        except (ValueError, KeyError):
            pass
    if rel.startswith("story/original/") and rel.endswith(".json"):
        try:
            data = json.loads(text)
            ep_id = data.get("id") or Path(rel).stem
            title = data.get("title_te") or data.get("title") or ep_id
            summary = json.dumps(data, ensure_ascii=False)[:6000]
            return [(f"{ep_id}:{title}"[:80], 1, len(lines), summary)]
        except ValueError:
            pass
    return _chunk_windows(text, Path(rel).stem, size=100)


def _chunk_windows(text: str, prefix: str, size: int = 120) -> list[tuple[str, int, int, str]]:
    lines = text.splitlines()
    if not lines:
        return []
    out: list[tuple[str, int, int, str]] = []
    for s in range(0, len(lines), size):
        e = min(len(lines), s + size)
        sym = prefix if len(lines) <= size else f"{prefix}:{s+1}-{e}"
        out.append((sym, s + 1, e, "\n".join(lines[s:e])))
    return out


def chunk_file(rel: str, text: str) -> list[tuple[str, int, int, str]]:
    ext = Path(rel).suffix.lower()
    if ext == ".py":
        return _chunk_python(text)
    if ext in (".js", ".mjs"):
        return _chunk_js(text)
    if ext == ".md":
        return _chunk_md(text)
    if ext == ".json":
        return _chunk_json(rel, text)
    return _chunk_windows(text, Path(rel).stem)


def log_metric(
    con: sqlite3.Connection,
    op: str,
    target: str,
    raw_bytes: int,
    out_bytes: int,
    cache_hit: bool,
    duration_ms: float,
    notes: str = "",
) -> None:
    con.execute(
        """INSERT INTO metrics(ts, op, target, raw_bytes, out_bytes, est_raw_tokens, est_out_tokens, cache_hit, duration_ms, notes)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (
            time.time(),
            op,
            target,
            raw_bytes,
            out_bytes,
            est_tokens(raw_bytes),
            est_tokens(out_bytes),
            1 if cache_hit else 0,
            round(duration_ms, 2),
            notes,
        ),
    )


def reindex(root: Path = ROOT, db_path: Path = DB_PATH) -> dict:
    t0 = time.monotonic()
    con = connect(db_path)
    existing = {r["path"]: r["sha256"] for r in con.execute("SELECT path, sha256 FROM files")}
    current_paths: set[str] = set()
    added = updated = skipped = removed = chunks_written = 0
    total_bytes = 0
    indexed_bytes = 0
    now = time.time()

    with con:
        for p in iter_index_files(root):
            rel = p.relative_to(root).as_posix()
            current_paths.add(rel)
            raw = p.read_bytes()
            total_bytes += len(raw)
            digest = sha256_bytes(raw)
            if existing.get(rel) == digest:
                skipped += 1
                continue
            text = raw.decode("utf-8", errors="replace")
            line_count = len(text.splitlines())
            kind = classify(rel)
            if rel in existing:
                con.execute("DELETE FROM chunks WHERE path=?", (rel,))
                updated += 1
            else:
                added += 1
            con.execute(
                """INSERT OR REPLACE INTO files(path, sha256, bytes, lines, kind, mtime, indexed_at)
                   VALUES (?,?,?,?,?,?,?)""",
                (rel, digest, len(raw), line_count, kind, p.stat().st_mtime, now),
            )
            pieces = chunk_file(rel, text)
            for sym, s_ln, e_ln, body in pieces:
                con.execute(
                    """INSERT INTO chunks(path, kind, symbol, start_line, end_line, sha256, content)
                       VALUES (?,?,?,?,?,?,?)""",
                    (rel, kind, sym, s_ln, e_ln, sha256_bytes(body.encode("utf-8")), body),
                )
                chunks_written += 1
            indexed_bytes += len(raw)

        for old_rel in set(existing) - current_paths:
            con.execute("DELETE FROM chunks WHERE path=?", (old_rel,))
            con.execute("DELETE FROM files WHERE path=?", (old_rel,))
            removed += 1

        dt = (time.monotonic() - t0) * 1000
        con.execute("INSERT OR REPLACE INTO state(key, value, updated_at) VALUES (?,?,?)", ("last_index_at", str(now), now))
        log_metric(
            con,
            "index",
            f"files:{len(current_paths)}",
            total_bytes,
            indexed_bytes,
            cache_hit=(added == 0 and updated == 0 and removed == 0),
            duration_ms=dt,
            notes=f"added={added} updated={updated} skipped={skipped} removed={removed}",
        )

    total_chunks = con.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    con.close()
    return {
        "db": str(db_path.relative_to(root)) if db_path.is_relative_to(root) else str(db_path),
        "db_bytes": db_path.stat().st_size,
        "files": len(current_paths),
        "chunks": total_chunks,
        "added": added,
        "updated": updated,
        "skipped": skipped,
        "removed": removed,
        "chunks_written": chunks_written,
        "total_bytes": total_bytes,
        "indexed_bytes": indexed_bytes,
        "duration_ms": round(dt, 1),
    }


def sanitize_fts_query(query: str) -> str:
    tokens = re.findall(r"[\w\u0c00-\u0c7f]+", query)
    if not tokens:
        return ""
    return " ".join(f'"{t}"' for t in tokens)


def search(query: str, kind: str | None = None, limit: int = 8, db_path: Path = DB_PATH) -> dict:
    t0 = time.monotonic()
    con = connect(db_path)
    fts_q = sanitize_fts_query(query)
    if not fts_q:
        con.close()
        return {"query": query, "results": [], "duration_ms": 0.0}
    sql = """
        SELECT c.id, c.path, c.kind, c.symbol, c.start_line, c.end_line,
               length(c.content) AS chunk_bytes, f.bytes AS file_bytes,
               snippet(chunks_fts, 3, '[', ']', ' ... ', 22) AS snip,
               bm25(chunks_fts, 3.0, 1.5, 0.5, 1.0) AS score
        FROM chunks_fts
        JOIN chunks c ON c.id = chunks_fts.rowid
        JOIN files f ON f.path = c.path
        WHERE chunks_fts MATCH ?
    """
    params: list = [fts_q]
    if kind:
        sql += " AND c.kind = ?"
        params.append(kind)
    sql += " ORDER BY score LIMIT ?"
    params.append(limit)
    rows = con.execute(sql, params).fetchall()
    results = [
        {
            "path": r["path"],
            "kind": r["kind"],
            "symbol": r["symbol"],
            "lines": f"{r['start_line']}-{r['end_line']}",
            "chunk_bytes": r["chunk_bytes"],
            "file_bytes": r["file_bytes"],
            "snippet": " ".join(r["snip"].split()),
        }
        for r in rows
    ]
    raw_bytes = sum({r["path"]: r["file_bytes"] for r in rows}.values())
    out_bytes = len(json.dumps(results, ensure_ascii=False).encode("utf-8"))
    dt = (time.monotonic() - t0) * 1000
    with con:
        log_metric(con, "find", query[:64], raw_bytes, out_bytes, cache_hit=True, duration_ms=dt, notes=f"hits={len(results)}")
    con.close()
    return {
        "query": query,
        "hits": len(results),
        "raw_files_bytes": raw_bytes,
        "returned_bytes": out_bytes,
        "duration_ms": round(dt, 2),
        "results": results,
    }


def get_section(rel_path: str, target: str, root: Path = ROOT, db_path: Path = DB_PATH) -> dict:
    t0 = time.monotonic()
    con = connect(db_path)
    full = root / rel_path
    if not full.is_file():
        con.close()
        raise FileNotFoundError(rel_path)
    raw = full.read_bytes()
    lines = raw.decode("utf-8", errors="replace").splitlines()
    if re.fullmatch(r"\d+(?:-\d+)?", target):
        parts = target.split("-")
        s = max(1, int(parts[0]))
        e = min(len(lines), int(parts[1]) if len(parts) == 2 else s + 40)
        symbol = f"lines:{s}-{e}"
    else:
        row = con.execute(
            """SELECT symbol, start_line, end_line FROM chunks
               WHERE path=? AND (symbol=? OR symbol LIKE ?)
               ORDER BY CASE WHEN symbol=? THEN 0 ELSE 1 END, start_line LIMIT 1""",
            (rel_path, target, f"%{target}%", target),
        ).fetchone()
        if not row:
            con.close()
            raise LookupError(f"Symbol '{target}' not found in {rel_path}")
        symbol, s, e = row["symbol"], row["start_line"], row["end_line"]
    body = "\n".join(f"{ln}: {lines[ln-1]}" for ln in range(s, e + 1))
    out_bytes = len(body.encode("utf-8"))
    dt = (time.monotonic() - t0) * 1000
    with con:
        log_metric(con, "get", f"{rel_path}::{symbol}", len(raw), out_bytes, cache_hit=True, duration_ms=dt)
    con.close()
    return {
        "path": rel_path,
        "symbol": symbol,
        "lines": f"{s}-{e}",
        "file_bytes": len(raw),
        "out_bytes": out_bytes,
        "content": body,
    }
