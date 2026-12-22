"""Build a clean Windows kit and optionally a separate local media archive."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import json
import re

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
FILES = """SETUP.cmd setup_windows.py requirements-win311.txt dong_goi.py
AGENTS.md CLAUDE.md GEMINI.md ANALYSIS-STANDARD.md HUONG-DAN.md
.gitignore README.md NOTICE LICENSE pyproject.toml
Phan-tich-gon.cmd Phan-tich-link.cmd Phan-tich.cmd Tai-video.cmd
phan_tich.py phan_tich_gon.py tai_video.py mau_vi.html
gon_ai.py gon_media.py gon_links.py kiem_tra_gon.py kiem_tra_link.py kiem_tra_media.py
docs/cases/videos/v12_oiioii_juicer_remake.mp4 docs/videomd.md docs/en/videomd.md""".split()


def archive(name, items):
    target = DIST / name
    temp = target.with_suffix(".partial")
    with ZipFile(temp, "w", ZIP_DEFLATED, compresslevel=3) as z:
        for path, rel in items:
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
                raise ValueError(str(path))
            z.write(path, "Rea-Video/" + str(rel).replace(chr(92), "/"))
    with ZipFile(temp) as z:
        if bad := z.testzip():
            raise ValueError(bad)
    temp.replace(target)
    print(target, target.stat().st_size)


def kit():
    for item in FILES:
        yield ROOT / item, item
    for folder in ("rea_video", "skills/rea-video", "i18n"):
        for p in sorted((ROOT / folder).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix.lower() in (
                    ".py", ".yaml", ".yml", ".md", ".json", ".html", ".css", ".js", ".txt", ".mo", ".po"):
                yield p, p.relative_to(ROOT)
    wheels = ROOT / "wheels311"
    if not wheels.is_dir():
        wheels = ROOT / ".cache/wheels311"
    if list(wheels.glob("*.whl")):
        for p in sorted(wheels.glob("*.whl")):
            yield p, "wheels311/" + p.name


def personal():
    for name in ("Phan-tich-link-Tiktok.cmd", "tiktok_tikwm_downloader.py"):
        if (ROOT / name).is_file():
            yield ROOT / name, name
    for folder in ("Videos", "downloads"):
        for p in (ROOT / folder).glob("*"):
            if p.is_file() and p.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"):
                yield p, p.relative_to(ROOT)
    for report in (ROOT / "out/gon").glob("*/report.json"):
        if not json.loads(report.read_text(encoding="utf8")).get("summary"):
            continue
        for p in report.parent.iterdir():
            if p.is_file() and re.fullmatch(
                    r"Bao-cao-tieng-Viet\.html|(?:report|summary|timeline|speech|batch-\d+|outline-\d+-\d+|review-\d+)\.json|"
                    r"note\.txt|audio\.wav|f\d+\.jpg", p.name):
                yield p, p.relative_to(ROOT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", action="store_true", help="Include a separate PRIVATE media ZIP")
    options = parser.parse_args()
    DIST.mkdir(exist_ok=True)
    archive("Rea-Video-Windows.zip", kit())
    if options.data:
        archive("Rea-Video-Du-lieu-rieng.zip", personal())
