import json
import tempfile
import unittest
from pathlib import Path

from sheet_research import build_grid_ranges, execute_cleanup, parse_video_id, plan_cleanup


class SheetResearchTests(unittest.TestCase):
    def test_parse_video_id(self):
        self.assertEqual(parse_video_id("7716545561909808405"), "7716545561909808405")
        self.assertEqual(
            parse_video_id("https://www.tiktok.com/@/video/7716545561909808405"),
            "7716545561909808405",
        )
        self.assertEqual(
            parse_video_id("https://www.tiktok.com/@user/video/7568095963349388565?is_from_webapp=1"),
            "7568095963349388565",
        )
        with self.assertRaises(ValueError):
            parse_video_id("not-an-id")

    def test_build_grid_ranges(self):
        self.assertEqual(build_grid_ranges(51.97, per_page=30), [(0, 30, 6, 5), (30, 22, 6, 4)])
        self.assertEqual(build_grid_ranges(5.0, per_page=30), [(0, 5, 5, 1)])

    def test_cleanup_removes_media_and_respects_boundaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dl = root / "downloads"
            gon = root / "out" / "gon"
            done_dir = gon / "aaa111"
            other_dir = gon / "bbb222"
            outside_file = root / "video_7716545561909808405.mp4"
            for d in (dl, done_dir, other_dir):
                d.mkdir(parents=True)

            target_video = dl / "video_7716545561909808405.mp4"
            other_video = dl / "video_1111111111111111111.mp4"
            target_video.write_bytes(b"mp4-data")
            other_video.write_bytes(b"keep-me")
            outside_file.write_bytes(b"outside")

            (done_dir / "manifest.json").write_text(
                json.dumps({"video_id": "7716545561909808405"}), encoding="utf-8"
            )
            (done_dir / "audio.wav").write_bytes(b"wav-data")
            (done_dir / "grid_00_29.jpg").write_bytes(b"jpg-data")
            (done_dir / "timeline.json").write_text("{}", encoding="utf-8")
            (other_dir / "timeline.json").write_text('{"source":"many.mp4"}', encoding="utf-8")

            # Chế độ keep_json chỉ xoá video, audio và ảnh.
            keep_plan = plan_cleanup(root, target="7716545561909808405", keep_json=True)
            self.assertEqual(keep_plan["dirs"], [])
            self.assertIn(str(target_video), keep_plan["files"])
            self.assertIn(str(done_dir / "audio.wav"), keep_plan["files"])
            self.assertIn(str(done_dir / "grid_00_29.jpg"), keep_plan["files"])
            self.assertNotIn(str(done_dir / "timeline.json"), keep_plan["files"])
            self.assertNotIn(str(outside_file), keep_plan["files"])
            self.assertNotIn(str(other_video), keep_plan["files"])

            # Chế độ mặc định (xoá hẳn) không đụng mục khác hoặc file ngoài downloads/.
            full_plan = plan_cleanup(root, all_done=True, keep_json=False)
            self.assertEqual(full_plan["dirs"], [str(done_dir)])
            self.assertEqual(full_plan["files"], [str(target_video)])
            self.assertTrue(target_video.exists())  # plan chưa xoá

            res = execute_cleanup(full_plan, project=root)
            self.assertEqual(len(res["removed_dirs"]), 1)
            self.assertEqual(len(res["removed_files"]), 1)
            self.assertFalse(done_dir.exists())
            self.assertFalse(target_video.exists())
            self.assertTrue(other_dir.exists())
            self.assertTrue(other_video.exists())
            self.assertTrue(outside_file.exists())


if __name__ == "__main__":
    unittest.main()
