"""Run from the unzipped project with python3 tests/test_pipeline.py."""
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import render_studio as render
from check_tracks import check
from verify_movie import groups, faststart


class Timeline(unittest.TestCase):
    def setUp(self):
        self.args = render.parser().parse_args(["E001", "--fps", "24", "--width", "540"])
        self.info = dict(episodeId="E001", fps=48, frames=7200, ready=True)

    def job(self, **extra):
        return render.settings(dict(episodeId="E001", **extra), self.args)

    def test_full_clock(self):
        job = self.job()
        seq, holes = render.clip(job, self.info, False)
        self.assertEqual((job["height"], len(seq), seq[-1], holes), (960, 3600, 7198, []))

    def test_odd_range(self):
        job = self.job(start=5, end=12)
        self.assertEqual(list(render.clip(job, self.info, False)[0]), [5,7,9,11])

    def test_missing_content(self):
        self.info.update(ready=False, unassigned=[[200, 500], [600, 1000]])
        render.clip(self.job(end=200), self.info, False)
        with self.assertRaises(ValueError):
            render.clip(self.job(end=201), self.info, False)
        self.assertEqual(render.clip(self.job(start=250, end=700), self.info, True)[1],
                         [[250,500],[600,700]])

    def test_bad_inputs(self):
        for bad in [dict(width=541), dict(fps=30), dict(name="../escape"), dict(start=True),
                    dict(subtitles="yes"), dict(start=15, end=15), dict(end=7201)]:
            with self.assertRaises(ValueError):
                render.clip(self.job(**bad), self.info, False)
        with self.assertRaises(ValueError):
            render.clip(self.job(), dict(self.info, episodeId="E002"), False)

    def test_cache_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "clip.mp4"
            p.write_bytes(b"checksummed test")
            rows = [dict(frame48=i) for i in range(3)]
            render.save(p.with_suffix(".json"), dict(rows=rows,sha256=render.digest(p)))
            self.assertEqual(render.cached(p, range(3)), rows)
            self.assertIsNone(render.cached(p, range(2)))
            p.write_bytes(b"short")
            self.assertIsNone(render.cached(p, range(3)))
            p.with_suffix(".json").write_text("{")
            self.assertIsNone(render.cached(p, range(3)))

    def test_qa_indices(self):
        self.assertEqual(groups([0,1,2,4,7,8]), [[0,2],[4,4],[7,8]])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "probe.mp4"
            p.write_bytes(b"\x00\x00\x00\x0cftypmoov\x00\x00\x00\x08mdat")
            self.assertFalse(faststart(p))

    def test_motion_review(self):
        def row(f, shot, x, sign):
            actor = dict(id="shiva", feet=[[x,22,0]], plant=[True], headQ=[0,0,0,sign])
            return dict(frame48=f, stats=dict(shotId=shot, poses=[actor]))
        out = check([row(0,"a",0,1), row(2,"a",4,-1), row(4,"b",1000,1)])
        self.assertEqual(out["inspect_frame48"], {"plant_drift":[2]})
        self.assertEqual(out["maxima"]["head_turn"]["value"], 0)
        self.assertEqual(out["adjacent_flat_foot_pairs"], 1)
        with self.assertRaises(ValueError):
            check([row(0,"a",0,1),row(3,"a",0,1)])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Needs FFmpeg")
class Encode(unittest.TestCase):
    def test_single_frame_tail(self):
        # Use a tiny synthetic encoder fixture. No browser or production files.
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            picture = subprocess.check_output(render.FF + ["-f","lavfi","-i","testsrc2=size=90x160",
                "-frames:v","1","-threads","1","-c:v","mjpeg","-f","image2pipe","pipe:1"])
            class Fixture:
                def evaluate(self, fn, payload):
                    return [{"frame48":payload[0]}, base64.b64encode(picture).decode()]
            args = render.parser().parse_args(["SUN", "--width","90","--end","7"])
            job = render.settings({"episodeId":"SUN"}, args)
            parts = []
            for first in (0,3,6):
                path = folder / f"part_{first}.mp4"
                frames = range(first, min(first+3,7))
                rows = render.capture(Fixture(),job,frames,path,[],args)
                self.assertEqual(render.cached(path,frames),rows)
                parts.append((path,len(rows)))
            score = folder / "score.wav"
            subprocess.run(render.FF + ["-f","lavfi","-i","sine=frequency=240:sample_rate=48000:duration=1",
                                        "-ac","2",str(score)],check=True)
            movie = render.mux(folder,parts,score,job,7,False)
            report = render.verify(movie,folder/"probe",7,48,90,160)
            self.assertTrue(report["technical_pass"], report["errors"])
            self.assertTrue(faststart(movie))
            self.assertTrue((folder/"probe.contact.jpg").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
