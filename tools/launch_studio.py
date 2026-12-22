"""Serve the bundled ARKIES editor and run its render queue on this computer."""
import argparse
from collections import deque
from hashlib import sha256
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import subprocess as sp
import sys
import threading
import webbrowser

ROOT = Path(__file__).resolve().parents[1]
MAX_BODY = 8 * 1024 * 1024
EXTENSIONS = {"movie": (".mp4", "MP4", "video/mp4"),
              "contact": (".contact.jpg", "Contact sheet", "image/jpeg"),
              "report": (".qa.json", "QA report", "application/json"),
              "frames": (".frames.json", "Frame log", "application/json")}
BRIDGE = b"""<script>
window.ARKIES_LOCAL = Object.freeze({
  async request(path,body) {
    if (!['/api/status','/api/queue','/api/cancel','/api/retry'].includes(path))
      throw Error('Unknown local endpoint');
    const r = await fetch(path,{credentials:'same-origin',redirect:'error',cache:'no-store',
      headers:{'Content-Type':'application/json','X-Arkies-Session':'SESSION_KEY'},
      method:body===undefined?'GET':'POST',body:body===undefined?undefined:JSON.stringify(body)});
    const data=await r.json();
    if(!r.ok) throw Error(data.error || 'Local render failed');
    return data;
  }
});
</script>"""


def encoded(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def length(eid):
    if eid == "SUN":
        return 604
    if eid == "PERF":
        return 576
    if isinstance(eid, str) and re.fullmatch(r"E\d{3}", eid, flags=re.ASCII) and 1 <= int(eid[1:]) <= 108:
        return 7200
    raise ValueError("Unknown episode")


def validate(data):
    if not isinstance(data, dict) or set(data) != {"version", "jobs", "project"} or type(data["version"]) != int or data["version"] != 1:
        raise ValueError("Expected a version 1 studio queue")
    project = data["project"]
    if project is not None:
        if not (isinstance(project, dict) and project.get("format") == "arkies/1"
                and isinstance(project.get("name"), str) and isinstance(project.get("edits"), dict)
                and isinstance(project.get("queue"), list)):
            raise ValueError("Invalid ARKIES project")
        length(project.get("active"))
        for eid, episode in project["edits"].items():
            if not isinstance(episode, dict) or episode.get("id") != eid or episode.get("frames") != length(eid):
                raise ValueError("Invalid edited timeline")
        # The pending queue is UI state. Only the explicitly submitted jobs run.
        project = {**project, "queue": []}
    jobs = data["jobs"]
    if not isinstance(jobs, list) or not 1 <= len(jobs) <= 108:
        raise ValueError("Send between 1 and 108 jobs")
    names = set()
    for job in jobs:
        if not isinstance(job, dict) or set(job) != {"episodeId","name","width","fps","start","end","subtitles"}:
            raise ValueError("Unexpected job fields")
        name = job["name"]
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", name) or name.lower() in names:
            raise ValueError("Use unique 1–80 character output names with letters, digits, underscores or dashes")
        names.add(name.lower())
        if any(type(job[x]) != int for x in ("width","fps","start","end")) or type(job["subtitles"]) != bool:
            raise ValueError("Expected integers and a true/false subtitles value")
        if job["width"] not in (180,270,360,540,720,1080) or job["fps"] not in (24,48):
            raise ValueError("Use a studio resolution and 24 or 48 fps")
        if not 0 <= job["start"] < job["end"] <= length(job["episodeId"]):
            raise ValueError("Invalid 48 Hz frame range")
    # Detect nonfinite JSON, even in inactive editing data.
    return project, jobs, sha256(encoded(project)).digest()


def terminate(child, force=False):
    if child.poll() is not None:
        return
    try:
        os.killpg(child.pid, signal.SIGKILL if force else signal.SIGTERM)
    except ProcessLookupError:
        pass


class RenderQueue:
    """A single worker launches one fixed command. Browser input is JSON only."""
    def __init__(self, root):
        self.root = root.resolve()
        self.output = self.root / "renders" / "local"
        self.output.mkdir(parents=True, exist_ok=True)
        if self.output.resolve() != self.output:
            raise ValueError("Use a local renders folder without symlinks")
        self.cv = threading.Condition()
        self.records = {}
        self.todo = deque()
        self.child = self.current = None
        self.stopping = False
        self.worker = threading.Thread(target=self.run, daemon=True)
        self.worker.start()

    def status(self):
        with self.cv:
            return {"jobs":[dict(v) for v in self.records.values()]}

    def submit(self, payload):
        project, jobs, key = validate(payload)
        with self.cv:
            ids = [sha256(key+encoded(job)).hexdigest()[:24] for job in jobs]
            if self.stopping or len(set(self.records).union(ids)) > 216:
                raise ValueError("The session queue is full. Finish these jobs before reopening the launcher.")
            # Identical submissions use the same cache and never double-enqueue.
            pending = {}
            for jid, job in zip(ids, jobs):
                if jid in self.records:
                    continue
                folder = self.output / jid
                folder.mkdir(mode=0o700, exist_ok=True)
                if folder.resolve() != folder:
                    raise ValueError("Invalid output directory")
                tmp = folder / ("queue-"+secrets.token_hex(8)+".tmp")
                try:
                    with tmp.open("xb") as fp:
                        fp.write(encoded({"version":1,"jobs":[job],"project":project}))
                    tmp.replace(folder / "queue.json")
                finally:
                    tmp.unlink(missing_ok=True)
                pending[jid] = dict(id=jid, name=job["name"], episodeId=job["episodeId"],
                    state="queued", done=0, total=((job["end"]-job["start"])*job["fps"]+47)//48,
                    message="Queued", links=[])
            # Only dispatch the batch once every job has a complete on-disk request.
            self.records.update(pending)
            self.todo.extend(pending)
            self.cv.notify()
            return self.status()

    def act(self, action, payload):
        if not isinstance(payload, dict) or set(payload) != {"id"} or not isinstance(payload["id"], str):
            raise ValueError("Supply a job ID")
        jid = payload["id"]
        with self.cv:
            row = self.records.get(jid)
            if not row:
                raise ValueError("Unknown job")
            if action == "retry" and row["state"] in {"cancelled","failed"}:
                row.update(state="queued", done=0, message="Queued for retry", links=[])
                self.todo.append(jid)
                self.cv.notify()
            elif action == "cancel" and row["state"] == "queued":
                self.todo.remove(jid)
                row.update(state="cancelled", message="Cancelled before rendering")
            elif action == "cancel" and row["state"] == "running" and jid == self.current:
                row.update(state="cancelling", message="Stopping renderer")
                terminate(self.child)
                timer = threading.Timer(3, terminate, args=(self.child,True))
                timer.daemon = True
                timer.start()
            else:
                raise ValueError("This job has already changed state")
            return self.status()

    def run(self):
        while True:
            with self.cv:
                self.cv.wait_for(lambda: self.stopping or self.todo)
                if self.stopping:
                    return
                jid = self.todo.popleft()
                row = self.records[jid]
                folder = self.output / jid
                cmd = [sys.executable, "-u", str(self.root / "tools/render_studio.py"),
                       "--queue", str(folder / "queue.json"), "--out", str(folder), "--chunk", "24"]
                try:
                    proc = sp.Popen(cmd, cwd=self.root, start_new_session=True, stdin=sp.DEVNULL,
                                    stdout=sp.PIPE, stderr=sp.STDOUT, text=True, errors="replace")
                except OSError:
                    row.update(state="failed",message="Cannot start Python renderer")
                    continue
                self.child, self.current = proc, jid
                row.update(state="running", message="Opening Chromium")
            last = ""
            delivered = None
            prefix = str(folder) + os.sep
            try:
                with proc.stdout as output:
                    for line in output:
                        line = line.strip()
                        if line:
                            last = line[-250:].replace(str(self.root),".")
                        if line.startswith(prefix) and "  |  Review flags:" in line:
                            delivered = line[len(prefix):].split("  |  Review flags:",1)[0]
                        match = re.fullmatch(re.escape(row["name"])+r"\s+(\d+)/(\d+)\s+reused (\d+)\s+([0-9.]+)s", line)
                        if match:
                            with self.cv:
                                if row["state"] == "running":
                                    row.update(done=min(int(match[1]),row["total"]),message=
                                        "Mixing and verifying" if match[1] == match[2] else f"{match[3]} reused · {match[4]}s")
                rc = proc.wait()
                with self.cv:
                    if row["state"] == "cancelling":
                        row.update(state="cancelled",message="Cancelled. Completed chunks retained.")
                    elif rc:
                        row.update(state="failed",message=last or f"Renderer exited {rc}")
                    else:
                        self.complete(jid, folder, row, delivered)
            except Exception as exc:
                terminate(proc, True)
                proc.wait()
                with self.cv:
                    row.update(state="failed", message="Could not verify output files. "+type(exc).__name__)
            finally:
                with self.cv:
                    self.child = self.current = None

    def complete(self, jid, folder, row, delivered):
        # Use the reported revision. A pre-existing file can have a later mtime.
        pattern = re.compile(re.escape(row["name"])+r"(?:\.v\d{3,})?\.mp4")
        if not delivered or not pattern.fullmatch(delivered):
            raise ValueError("Renderer did not publish this job")
        file = folder / delivered
        stem = file.stem
        links = []
        for kind, (ext, label, _) in EXTENSIONS.items():
            path = folder / (stem+ext)
            if path.resolve() != path or not path.is_file():
                raise ValueError("Invalid output")
            links.append({"label":label,"url":f"/files/{jid}/{kind}"})
        qa = json.loads((folder/(stem+".qa.json")).read_text())
        job = json.loads((folder/"queue.json").read_text())["jobs"][0]
        if (qa.get("technical_pass") is not True or qa.get("decoded_frames") != row["total"]
                or any(qa.get("job",{}).get(k) != v for k,v in job.items())):
            raise ValueError("Delivery check failed")
        checksum = sha256()
        with file.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                checksum.update(block)
        if checksum.hexdigest() != qa.get("sha256"):
            raise ValueError("Movie checksum does not match the QA report")
        msg = "Review flagged frames and audio" if qa.get("review") else "Ready for review"
        row.update(state="done",done=row["total"],message=msg,links=links,stem=stem)

    def download(self, jid, kind):
        with self.cv:
            row = self.records.get(jid)
            if not row or row["state"] != "done" or kind not in EXTENSIONS:
                return None
            ext, _, mime = EXTENSIONS[kind]
            target = self.output / jid / (row["stem"]+ext)
            if target.resolve() != target or not target.is_file():
                return None
            return target, mime

    def close(self):
        with self.cv:
            self.stopping = True
            if self.child is not None:
                terminate(self.child, True)
            self.cv.notify()
        self.worker.join(5)


class LocalHTTP(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port, root=ROOT):
        super().__init__(("127.0.0.1",port), Handler)
        self.host = "127.0.0.1:"+str(self.server_port)
        self.origin = "http://"+self.host
        self.boot = "/start/"+secrets.token_urlsafe(32)
        self.start_url = self.origin+self.boot
        self.auth = secrets.token_urlsafe(32)
        self.cookie_name = "arkies_"+str(self.server_port)
        self.csrf = secrets.token_urlsafe(32)
        self.guard = threading.Lock()
        html = (root / "ARKIES_Studio.html").read_bytes()
        if b"</head>" not in html:
            raise ValueError("Rebuild ARKIES_Studio.html first")
        self.editor = html.replace(b"</head>", b'<link rel="icon" href="data:,">'+
                                   BRIDGE.replace(b"SESSION_KEY",self.csrf.encode())+b"</head>",1)
        self.queue = RenderQueue(root)

    def server_close(self):
        if hasattr(self,"queue"):
            self.queue.close()
        super().server_close()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # Never log the bootstrap token.

    def setup(self):
        super().setup()
        self.connection.settimeout(12)

    def headers_for(self, code, mime, n):
        self.send_response(code)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(n))
        self.send_header("Cache-Control","no-store")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; media-src data: blob:; connect-src 'self' data: blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")

    def reply(self, code, obj):
        data = encoded(obj)
        self.headers_for(code,"application/json",len(data))
        self.end_headers()
        self.wfile.write(data)

    def authorized(self):
        s = self.server
        if self.headers.get_all("Host") != [s.host] or self.headers.get("Origin",s.origin) != s.origin:
            return False
        if self.headers.get("Sec-Fetch-Site","none") not in {"none","same-origin"}:
            return False
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get("Cookie",""))
            if not secrets.compare_digest(cookie[s.cookie_name].value,s.auth):
                return False
            return not self.path.startswith("/api/") or secrets.compare_digest(self.headers.get("X-Arkies-Session",""),s.csrf)
        except Exception:
            return False

    def do_GET(self):
        s = self.server
        if self.path.startswith("/start/") and self.headers.get_all("Host") == [s.host]:
            with s.guard:
                if s.boot and secrets.compare_digest(self.path.encode(),s.boot.encode()):
                    s.boot = None
                    self.headers_for(303,"text/plain",0)
                    self.send_header("Location","/")
                    self.send_header("Set-Cookie",f"{s.cookie_name}={s.auth}; HttpOnly; SameSite=Strict; Path=/")
                    self.end_headers()
                    return
        if not self.authorized():
            return self.reply(403,{"error":"Open the launcher URL in this browser."})
        if self.path == "/":
            self.headers_for(200,"text/html; charset=utf-8",len(s.editor))
            self.end_headers()
            return self.wfile.write(s.editor)
        if self.path == "/api/status":
            return self.reply(200,s.queue.status())
        match = re.fullmatch(r"/files/([a-f0-9]{24})/([a-z]+)",self.path)
        found = match and s.queue.download(*match.groups())
        if found:
            file, mime = found
            with file.open("rb") as stream:
                self.headers_for(200,mime,os.fstat(stream.fileno()).st_size)
                self.send_header("Content-Disposition",f'attachment; filename="{file.name}"')
                self.end_headers()
                shutil.copyfileobj(stream,self.wfile)
            return
        self.reply(404,{"error":"Unknown resource"})

    def do_POST(self):
        if not self.authorized() or self.headers.get("Origin") != self.server.origin:
            return self.reply(403,{"error":"Local session required"})
        if self.path not in {"/api/queue","/api/cancel","/api/retry"}:
            return self.reply(404,{"error":"Unknown endpoint"})
        if self.headers.get_content_type() != "application/json" or "Transfer-Encoding" in self.headers:
            return self.reply(415,{"error":"Send JSON with a content length"})
        sizes = self.headers.get_all("Content-Length") or []
        if len(sizes)!=1 or not re.fullmatch(r"[0-9]{1,9}",sizes[0]) or not 0<int(sizes[0])<=MAX_BODY:
            return self.reply(413,{"error":"Queue must fit in 8 MiB"})
        try:
            body = json.loads(self.rfile.read(int(sizes[0])).decode())
            q = self.server.queue
            out = q.submit(body) if self.path=="/api/queue" else q.act(self.path.split("/")[-1],body)
        except (ValueError,TypeError,OverflowError,RecursionError) as exc:
            return self.reply(400,{"error":str(exc)[:160]})
        except OSError:
            return self.reply(500,{"error":"Cannot write the local render folder"})
        self.reply(200,out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port",type=int,default=8765,help="Loopback port, or 0 for an available one")
    p.add_argument("--no-open",action="store_true",help="Print the private URL without opening a browser")
    args = p.parse_args()
    if os.name != "posix":
        p.error("The launcher needs POSIX process groups. Use render_studio.py directly on other hosts.")
    with LocalHTTP(args.port) as server:
        print("Open this single-use URL on this computer. Keep this terminal open.\n"+server.start_url,flush=True)
        if not args.no_open:
            webbrowser.open(server.start_url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Stopping the local renderer.")


if __name__ == "__main__":
    main()
