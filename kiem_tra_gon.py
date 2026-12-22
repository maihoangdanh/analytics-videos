"""Chạy bằng .venv/Scripts/python.exe kiem_tra_gon.py. Không dùng mạng."""
import tempfile
from pathlib import Path
import unittest

from gon_ai import FIELDS, SUMMARY, analyze, groups, check
from gon_media import read, prepare
from phan_tich_gon import ROOT, render


class Fake:
    def __init__(self, rows, fail=None):
        self.pending = iter(rows)
        self.fail = fail
        self.calls = 0

    def ask_json(self, prompt, pictures, max_tokens):
        self.calls += 1
        if self.calls == self.fail:
            raise InterruptedError()
        if not pictures:
            return dict.fromkeys(SUMMARY, "test")
        assert all(m == "image/jpeg" and p.exists() for p, m in pictures)
        return dict(context="test", shots=[
            dict(dict.fromkeys(FIELDS, "test"), id=r["id"], uncertain=False)
            for r in next(self.pending)])


class Tests(unittest.TestCase):
    def test_batches(self):
        for n in (1, 10, 11, 50, 101, 1001):
            rows = [{"id": i+1, "frames": [1, 2, 3]} for i in range(n)]
            batches = list(groups(rows))
            self.assertEqual(len(batches), (n+9)//10)
            self.assertEqual(sum(batches, []), rows)
            with self.assertRaises(ValueError):
                check(dict(context="test", shots=[]), rows)

    def test_resume(self):
        import subprocess
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            f = Path(tmp)
            v = f/"many.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                "cellauto=s=160x96:rate=2:random_seed=99", "-vf", "fps=24,format=yuv420p",
                "-t", "53", "-c:v", "libx264", "-preset", "ultrafast", str(v)], check=True)
            meta = prepare(v, f)
            rows = meta["shots"]
            self.assertEqual(len(rows), 106)
            batches = list(groups(rows))
            with self.assertRaises(InterruptedError):
                analyze(v, f, meta, Fake(batches, fail=4))
            self.assertEqual(len(list(f.glob("batch-*.json"))), 3)
            client = Fake(batches[3:])
            answers, summary = analyze(v, f, meta, client)
            # 8 remaining batches, 6 partial outlines (20 shots each), 1 final summary.
            self.assertEqual(len(list(f.glob("outline-*.json"))), 6)
            self.assertEqual(client.calls, 8 + 6 + 1)
            self.assertEqual([a["id"] for a in answers], list(range(1, 107)))
            self.assertEqual(analyze(v, f, meta, Fake([], fail=1)), (answers, summary))
            summary["title"] = "</script><img src=x>"
            html = render(v, f, meta, answers, summary).read_text(encoding="utf8")
            self.assertNotIn(summary["title"], html)
            self.assertEqual(len(read(f/"report.json")["shots"]), 106)

    def test_detail(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            from gon_media import save
            f = Path(tmp)
            v = ROOT/"docs/cases/videos/v12_oiioii_juicer_remake.mp4"
            rows = [dict(id=1, start=0., end=1., frames=[0], times=[0.])]
            batch = Fake([rows]).ask_json("", [(v, "image/jpeg")], 0)
            batch["shots"][0]["uncertain"] = True
            save(f/"batch-0001.json", batch)
            ans, _ = analyze(v, f, dict(shots=rows, audio="test"), Fake([rows]))
            self.assertFalse(ans[0]["uncertain"])
            self.assertEqual(len(list(f.glob("extra*.jpg"))), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
