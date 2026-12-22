"""Create the project-local Windows environment and verify the installed tools."""
from datetime import datetime
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PY = ENV / "Scripts/python.exe"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    if sys.version_info[:2] != (3, 11) or sys.maxsize <= 2**32:
        sys.exit("Can Python 3.11 x64.")
    os.environ["PYTHONUTF8"] = "1"
    for name in ("Videos", "downloads", "out"):
        (ROOT / name).mkdir(exist_ok=True)
    marker = ENV / ".rea-video-location"
    location = str(ROOT) + "\n" + str(Path(sys.base_prefix))
    if ENV.exists():
        cfg = ENV / "pyvenv.cfg"
        if not cfg.is_file() or ENV.is_symlink():
            sys.exit("Khong the xac minh .venv. Vui long giu rieng thu muc nay.")
        settings = cfg.read_text(encoding="utf8", errors="replace")
        valid = (marker.read_text(encoding="utf8") == location if marker.exists()
                 else str(ENV).casefold() in settings.casefold() and
                 sys.base_prefix.casefold() in settings.casefold() and "3.11." in settings)
        if not valid or not PY.is_file():
            backup = ROOT / datetime.now().strftime(".venv-backup-%Y%m%d-%H%M%S")
            ENV.rename(backup)
            print("Da giu moi truong cu tai", backup, flush=True)
    if not PY.exists():
        run(sys.executable, "-I", "-m", "venv", str(ENV))
    marker.write_text(location, encoding="utf8")
    wheels = ROOT / "wheels311"
    pip = [str(PY), "-m", "pip", "install", "--disable-pip-version-check"]
    if wheels.is_dir():
        pip += ["--no-index", "--find-links", str(wheels)]
    run(*pip, "setuptools>=70", "wheel", "-r", "requirements-win311.txt")
    run(*pip, "--no-build-isolation", "--no-deps", "-e", ".")
    print("[4/4] Kiem tra moi truong", flush=True)
    run(PY, "-m", "pip", "check")
    run(PY, "-c", "import tkinter, cv2, PIL, numpy, yaml, onnxruntime, videomd, "
        "yt_dlp, rapidocr_onnxruntime, sherpa_onnx, phan_tich_gon; "
        "from kiem_tra_media import inspect_file; from pathlib import Path; "
        "print(inspect_file(Path('docs/cases/videos/v12_oiioii_juicer_remake.mp4')))")
    subprocess.run([ENV / "Scripts/rea-video.exe", "--help"], cwd=ROOT,
                   stdout=subprocess.DEVNULL, check=True)
    print("OK - Da san sang. Mo HUONG-DAN.md hoac Phan-tich-gon.cmd.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
