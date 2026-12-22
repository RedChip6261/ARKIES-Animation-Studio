"""Unit tests for ARKIES Code_Zero SQLite FTS5 context optimization tools."""
import sys
import tempfile
import unittest
from pathlib import Path

CTX_DIR = Path(__file__).resolve().parents[1] / "tools" / "ctx"
sys.path.insert(0, str(CTX_DIR))

import db  # noqa: E402
import arkies_ctx as ctx  # noqa: E402


class ContextEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "src").mkdir()
        (self.root / "docs").mkdir()
        self.js = self.root / "src" / "sample.js"
        self.js.write_text(
            "import {V} from './weave.js';\n"
            "export function hairCap(m, d) {\n"
            "  const apex = 66;\n"
            "  return apex;\n"
            "}\n"
            "export function moveHair(m, k) {\n"
            "  return k.hairMotion;\n"
            "}\n",
            encoding="utf-8",
        )
        self.md = self.root / "docs" / "notes.md"
        self.md.write_text(
            "# Canon\nKrishna carries అదృశ్య అగ్ని.\n\n## Seal\nRight wrist seal.\n",
            encoding="utf-8",
        )
        self.db_path = self.root / "index.db"

    def tearDown(self):
        self.tmp.cleanup()

    def test_incremental_index_and_prune(self):
        r1 = db.reindex(root=self.root, db_path=self.db_path)
        self.assertEqual(r1["added"], 2)
        self.assertEqual(r1["skipped"], 0)
        self.assertGreaterEqual(r1["chunks"], 4)

        r2 = db.reindex(root=self.root, db_path=self.db_path)
        self.assertEqual(r2["added"], 0)
        self.assertEqual(r2["updated"], 0)
        self.assertEqual(r2["skipped"], 2)

        self.js.write_text(self.js.read_text() + "// edit\n", encoding="utf-8")
        r3 = db.reindex(root=self.root, db_path=self.db_path)
        self.assertEqual(r3["updated"], 1)
        self.assertEqual(r3["skipped"], 1)

        self.md.unlink()
        r4 = db.reindex(root=self.root, db_path=self.db_path)
        self.assertEqual(r4["removed"], 1)

    def test_fts_search_and_telugu(self):
        db.reindex(root=self.root, db_path=self.db_path)
        res = db.search("hairCap", db_path=self.db_path)
        self.assertGreaterEqual(res["hits"], 1)
        self.assertEqual(res["results"][0]["symbol"], "hairCap")
        self.assertLess(res["returned_bytes"], res["raw_files_bytes"] + 500)

        te = db.search("అదృశ్య", db_path=self.db_path)
        self.assertGreaterEqual(te["hits"], 1)
        self.assertEqual(te["results"][0]["path"], "docs/notes.md")

    def test_targeted_get_symbol_and_range(self):
        db.reindex(root=self.root, db_path=self.db_path)
        s = db.get_section("src/sample.js", "hairCap", root=self.root, db_path=self.db_path)
        self.assertIn("const apex = 66;", s["content"])
        self.assertNotIn("moveHair", s["content"])
        self.assertLess(s["out_bytes"], s["file_bytes"])

        rng = db.get_section("src/sample.js", "2-4", root=self.root, db_path=self.db_path)
        self.assertIn("2: export function hairCap", rng["content"])

    def test_filter_output_noise_and_errors(self):
        ok_out = "npm notice foo\nnpm warn bar\nline 1\nline 2\nVerified 10 items\n"
        filt_ok = ctx.filter_output(ok_out, 0)
        self.assertNotIn("npm notice", filt_ok)
        self.assertIn("Verified 10 items", filt_ok)

        bad_out = "ok\nok\nValueError: bad frame 42\ndone\n"
        filt_bad = ctx.filter_output(bad_out, 1)
        self.assertIn("ValueError: bad frame 42", filt_bad)
        self.assertNotIn("ok\nok", filt_bad)

    def test_exec_cache_hit_and_invalidation(self):
        orig_db = db.DB_PATH
        orig_root = ctx.ROOT
        try:
            db.DB_PATH = self.db_path
            ctx.ROOT = self.root
            r1 = ctx.run_cached("t:echo", [sys.executable, "-c", "print('Verified 1')"], ["src/sample.js"])
            self.assertFalse(r1["cache_hit"])
            self.assertEqual(r1["exit_code"], 0)
            r2 = ctx.run_cached("t:echo", [sys.executable, "-c", "print('Verified 1')"], ["src/sample.js"])
            self.assertTrue(r2["cache_hit"])
            self.js.write_text(self.js.read_text() + "// change\n", encoding="utf-8")
            r3 = ctx.run_cached("t:echo", [sys.executable, "-c", "print('Verified 1')"], ["src/sample.js"])
            self.assertFalse(r3["cache_hit"])
        finally:
            db.DB_PATH = orig_db
            ctx.ROOT = orig_root


if __name__ == "__main__":
    unittest.main()
