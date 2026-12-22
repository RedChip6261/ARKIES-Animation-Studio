"""Loopback + queue integration tests. A temporary Python worker stands in for Chromium."""
from copy import deepcopy
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import launch_studio as local


def job(name="Take_A", **edits):
    return dict({"name": name, "episodeId": "E001", "start": 11, "end": 16,
                 "width": 360, "fps": 24, "subtitles": True}, **edits)


def batch(*jobs):
    return {"version": 1,
            "project": {"format": "arkies/1", "name": "అదృశ్య అగ్ని", "active": "E001",
                        "revision": 3, "edits": {}, "queue": list(jobs)},
            "jobs": list(jobs)}


# No playable media is generated. This fixture exercises the real subprocess
# boundary, deterministic queue snapshots, signal handling and report checks.
WORKER = r"""
import json, os, sys, time, hashlib
from pathlib import Path
assert sys.argv[1] == '--queue' and sys.argv[3] == '--out'
assert sys.argv[5:] == ['--chunk', '24']
folder = Path(sys.argv[4])
data = json.loads(Path(sys.argv[2]).read_bytes())
assert data['project'] is None or data['project']['queue'] == []
j, = data['jobs']
n = j['name']
attempt = folder / 'ran.once'
if not attempt.exists():
    attempt.write_text('1')
    if n == 'Wait':
        print('Wait  1/3  reused 0  1.2s', flush=True)
        time.sleep(30)
        raise RuntimeError('Cancellation did not arrive')
    if n == 'Fail':
        raise ValueError('fixture error')
total = len(range(j['start'],j['end'],48//j['fps']))
print(f'{n}  {total}/{total}  reused 0  3.2s')
stem = n + '.v002'
movie = folder / (stem + '.mp4')
movie.write_bytes(b'fixture')
(folder / (stem + '.frames.json')).write_text('[]')
(folder / (stem + '.contact.jpg')).write_bytes(b'contact')
report = dict(technical_pass=True, decoded_frames=total, sha256=hashlib.sha256(b'fixture').hexdigest(),
              review=['luma_change_at'] if n == 'Flag' else [], job=j)
if n == 'BadQA':
    report['technical_pass'] = False
if n == 'Truncated':
    report['decoded_frames'] -= 1
if n == 'WrongJob':
    report['job']['fps'] = 48
if n == 'Changed':
    movie.write_bytes(b'changed')
(folder / (stem + '.qa.json')).write_text(json.dumps(report))
# An older revision has a newer timestamp. It must never be served.
old = folder / (n + '.mp4')
old.write_bytes(b'old')
os.utime(old, (time.time()+60, time.time()+60))
if n != 'NoDelivery':
    print(f"{movie}  |  Review flags: {report['review']}")
"""


class Validation(unittest.TestCase):
    def test_allowed_ranges_and_ui_snapshot(self):
        for name, size in (("SUN",604),("PERF",576),("E001",7200),("E108",7200)):
            data = batch(job(episodeId=name, start=0, end=size, width=1080, fps=48))
            snapshot, jobs, digest = local.validate(data)
            self.assertEqual(snapshot['queue'], [])
            self.assertEqual(data['project']['queue'], jobs)
            data['project']['queue'] = [job("other")]
            self.assertEqual(digest, local.validate(data)[2])
            with self.assertRaises(ValueError):
                local.validate(batch(job(episodeId=name, start=0, end=size+1)))

    def test_job_validation(self):
        invalid = [batch(), batch(job(), job("take_a")), batch(*[job(f"j{i}") for i in range(109)]),
                   {**batch(job()),"version":True}, {**batch(job()),"project":{}},
                   {**batch(job()), "customArg":"x"}, batch(job(command="x"))]
        for edit in ({"name":"../outside"}, {"name":"a"*81}, {"width": 999}, {"fps": 25},
                     {"episodeId":"E109"}, {"episodeId":"E000"}, {"episodeId":"E००१"},
                     {"start":True}, {"start":-1}, {"start":16}, {"subtitles":1}):
            invalid.append(batch(job(**edit)))
        for index, data in enumerate(invalid):
            with self.subTest(index=index), self.assertRaises(ValueError):
                local.validate(data)
        bad = batch(job())
        bad["project"]["edits"]["E001"] = {"id": "E001", "frames": 604}
        with self.assertRaises(ValueError):
            local.validate(bad)


@unittest.skipUnless(os.name == "posix", "POSIX subprocess groups required")
class Loopback(unittest.TestCase):
    def setUp(self):
        s = tempfile.TemporaryDirectory()
        self.addCleanup(s.cleanup)
        self.root = Path(s.name).resolve()
        (self.root / "tools").mkdir()
        (self.root / "tools/render_studio.py").write_text(WORKER)
        (self.root / "ARKIES_Studio.html").write_text("<head></head><body>editor</body>")
        self.http = local.LocalHTTP(0, self.root)
        self.addCleanup(self.http.server_close)
        t = threading.Thread(target=self.http.serve_forever, args=(.02,),daemon=True)
        t.start()
        self.addCleanup(t.join, 2)
        self.addCleanup(self.http.shutdown)
        self.headers = {}

    def fetch(self, path, body=None, headers=None, code=200):
        conn = HTTPConnection("127.0.0.1", self.http.server_port, timeout=4)
        try:
            hdr = dict(self.headers)
            if headers:
                hdr.update(headers)
            if body is not None:
                hdr.setdefault("Content-Type","application/json")
                if not isinstance(body, bytes):
                    body = json.dumps(body).encode()
            conn.request("GET" if body is None else "POST", path, body=body, headers=hdr)
            res = conn.getresponse()
            contents = res.read()
            self.assertEqual(res.status, code, path)
            if res.getheader("Content-Type") == "application/json":
                contents = json.loads(contents)
            return contents, res.headers
        finally:
            conn.close()

    def auth(self):
        start = self.http.boot
        _, hdr = self.fetch(start, code=303)
        self.assertEqual(hdr["Location"], "/")
        self.assertIn("HttpOnly", hdr["Set-Cookie"])
        self.fetch(start, code=403)
        self.headers["Cookie"] = hdr["Set-Cookie"].split(";")[0]
        doc, headers = self.fetch("/")
        self.assertIn(b"window.ARKIES_LOCAL", doc)
        self.assertIn(self.http.csrf.encode(), doc)
        self.assertNotIn(b"SESSION_KEY", doc)
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.fetch("/api/status", code=403)
        self.headers["X-Arkies-Session"] = self.http.csrf
        self.headers["Origin"] = self.http.origin

    def wait_for(self, name, want, progress=None):
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            status = self.fetch("/api/status")[0]["jobs"]
            row = next(v for v in status if v["name"] == name)
            if row["state"] == want and (progress is None or row["done"] == progress):
                return row
            time.sleep(.02)
        self.fail(f"Expected {want} for {name}. Got {row}")

    def test_loopback_and_request_boundaries(self):
        self.assertEqual(self.http.server_address[0], "127.0.0.1")
        self.fetch("/", code=403)
        self.fetch("/api/status", code=403)
        self.auth()
        self.fetch("/api/status",headers={"Host":"invalid.local"},code=403)
        self.fetch("/api/status",headers={"Sec-Fetch-Site":"cross-site"},code=403)
        self.fetch("/api/queue",batch(job()),headers={"Origin":"null"},code=403)
        self.fetch("/api/queue",batch(job()),headers={"X-Arkies-Session":"expired"},code=403)
        self.fetch("/api/queue",batch(job()),headers={"Content-Type":"text/plain"},code=415)
        self.fetch("/api/queue",b"{}",headers={"Content-Length":str(local.MAX_BODY+1)},code=413)
        self.fetch("/api/queue",b"{",code=400)
        self.fetch("/api/queue",batch(job("../bad")),code=400)
        self.fetch("/api/retry",{"id":"missing"},code=400)
        self.fetch("/api/custom",{},code=404)
        self.fetch("/files/unknown",code=404)
        self.assertEqual(self.fetch("/api/status")[0]["jobs"], [])

    def test_cancel_waiting_and_running_then_retry(self):
        self.auth()
        req = batch(job("Wait"), job("Next"))
        first, second = self.fetch("/api/queue",req)[0]["jobs"]
        self.assertEqual(first["total"], 3)
        self.wait_for("Wait", "running", 1)
        self.wait_for("Next", "queued")
        duplicate = deepcopy(req)
        duplicate["project"]["queue"] = []
        self.assertEqual(len(self.fetch("/api/queue",duplicate)[0]["jobs"]),2)
        self.fetch("/api/cancel",{"id":second["id"]})
        self.wait_for("Next","cancelled")
        self.fetch("/api/cancel",{"id":first["id"]})
        self.wait_for("Wait","cancelled")
        self.fetch("/api/retry",{"id":first["id"]})
        self.wait_for("Wait","done",3)
        self.fetch("/api/retry",{"id":first["id"]},code=400)
        self.fetch("/api/retry",{"id":second["id"]})
        self.wait_for("Next","done",3)

    def test_failure_continues_batch_and_reports(self):
        self.auth()
        self.fetch("/api/queue",batch(job("Fail"),job("Flag")))
        failed = self.wait_for("Fail","failed")
        self.assertIn("fixture error",failed["message"])
        self.assertFalse(failed["links"])
        done = self.wait_for("Flag","done")
        self.assertEqual(done["stem"],"Flag.v002")
        self.assertIn("Review",done["message"])
        self.assertEqual(len(done["links"]),4)
        for link in done["links"]:
            dest = link["url"]
            self.fetch(dest,headers={"Cookie":""},code=403)
            data, headers = self.fetch(dest)
            self.assertIn('filename="Flag.v002.',headers["Content-Disposition"])
            if dest.endswith("/movie"):
                self.assertEqual(data,b"fixture")
        dest = "/files/" + done["id"] + "/movie"
        item = self.http.queue.output / done["id"] / "Flag.v002.mp4"
        item.unlink()
        item.symlink_to(self.root / "ARKIES_Studio.html")
        self.fetch(dest,code=404)
        self.fetch("/api/retry",{"id":failed["id"]})
        self.wait_for("Fail","done")

    def test_reject_stale_and_damaged_outputs(self):
        self.auth()
        cases = ["Truncated","WrongJob","BadQA","Changed","NoDelivery"]
        self.fetch("/api/queue",batch(*(job(n) for n in cases)))
        for name in cases:
            row = self.wait_for(name,"failed")
            self.assertEqual(row["links"],[])
            self.fetch("/files/"+row["id"]+"/movie",code=404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
