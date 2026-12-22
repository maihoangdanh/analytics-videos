"""Tải HTTP thực bằng yt-dlp, chỉ dùng video mẫu trên máy."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import phan_tich_gon as app
from gon_media import read


class LinkTest(unittest.TestCase):
    def test_single_bulk_and_cache(self):
        with tempfile.TemporaryDirectory(dir=app.ROOT / "out") as tmp:
            work = Path(tmp)
            web = work / "web"
            web.mkdir()
            shutil.copyfile(app.ROOT / "mau_vi.html", work / "mau_vi.html")
            shutil.copyfile(app.ROOT / "docs/cases/videos/v12_oiioii_juicer_remake.mp4", web / "one.mp4")
            import subprocess
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(web/"one.mp4"),
                            "-t", "1.5", "-c", "copy", str(web/"two.mp4")], check=True)
            hits = []

            class Handler(SimpleHTTPRequestHandler):
                def __init__(self, *args, **kwargs):
                    super().__init__(*args, directory=str(web), **kwargs)

                def log_message(self, *args):
                    pass

                def do_GET(self):
                    hits.append(self.path)
                    if self.path == "/redirect":
                        self.send_response(302)
                        self.send_header("Location", "/two.mp4")
                        self.end_headers()
                    else:
                        super().do_GET()

            with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, patch.object(app, "ROOT", work):
                Thread(target=server.serve_forever, daemon=True).start()
                url = f"http://127.0.0.1:{server.server_port}/"
                first = url+"one.mp4?test=1&v=2"
                try:
                    report, failed = app.process([first])
                    self.assertEqual(failed, 0)
                    meta = read(report.parent/"report.json")
                    self.assertEqual(len(meta["shots"]), 8)
                    self.assertNotIn("test=1", meta["platform"]["origin"])
                    before = hits.count("/one.mp4?test=1&v=2")
                    self.assertGreater(before, 0)
                    path = work/"links.txt"
                    path.write_text(f"{first}\n{url}missing.mp4\n{first}\n{url}redirect\n", encoding="utf-8-sig")
                    page, failed = app.process([str(path)], links_only=True)
                    self.assertEqual(failed, 1)
                    html = page.read_text(encoding="utf8")
                    self.assertIn("2/3", html)
                    self.assertEqual(html.count("<a href="), 2)
                    self.assertIn("missing.mp4", html)
                    self.assertEqual(hits.count("/one.mp4?test=1&v=2"), before)
                    self.assertEqual(len(list((work/"out/gon").glob("*/timeline.json"))), 2)
                finally:
                    server.shutdown()


if __name__ == "__main__":
    unittest.main(verbosity=2)
