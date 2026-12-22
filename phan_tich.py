"""Phân tích video trên Windows bằng môi trường riêng của dự án."""
import argparse
import os
from datetime import datetime
from pathlib import Path
import subprocess
import sys
import tempfile
from kiem_tra_media import inspect_file

ROOT = Path(__file__).resolve().parent


def main():
    os.environ.setdefault("REA_VIDEO_MODELS", str(ROOT / ".cache" / "models"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("videos", type=Path, nargs="*")
    parser.add_argument("--quick", action="store_true", help="Bỏ OCR và nhận dạng lời nói")
    args = parser.parse_args()
    if not args.videos:
        from tkinter import Tk, filedialog
        window = Tk()
        window.withdraw()
        args.videos = [Path(name) for name in filedialog.askopenfilenames(
            initialdir=ROOT / "Videos", title="Chọn video cần phân tích")]
        window.destroy()
    for video in args.videos:
        video = video.resolve()
        if not video.is_file():
            parser.error(f"Không tìm thấy {video}")
        print(inspect_file(video))
        (ROOT / "out").mkdir(exist_ok=True)
        prefix = video.stem[:36] + datetime.now().strftime("-%Y%m%d-%H%M%S-")
        dest = Path(tempfile.mkdtemp(dir=ROOT / "out", prefix=prefix))
        print(f"Kết quả lưu tại {dest}", flush=True)
        command = [str(ROOT / ".venv/Scripts/rea-video.exe"), "decompose",
                   str(video), "-o", str(dest), "--lang", "en", "--no-vlm"]
        if args.quick:
            command.extend(["--no-ocr", "--no-asr", "--no-speakers", "--no-stems"])
        subprocess.run(command, check=True, cwd=ROOT, env=dict(os.environ, PYTHONUTF8="1"))
        report = dest / "report.html"
        if not report.is_file():
            sys.exit("Chưa tạo được báo cáo HTML.")
        print(report)
        if not args.quick:
            os.startfile(str(report))


if __name__ == "__main__":
    main()
