"""Quy trình Sheet-Research: ID video -> tải về -> tách cảnh -> ảnh/audio (không HTML) -> dọn dẹp.

Các lệnh chính:
  prepare <ID_HOAC_URL> [--no-download] [--asr]   Chuẩn bị dữ liệu phân tích, không dựng HTML.
  status                                          Xem các thư mục tạm và tệp video trong downloads/.
  cleanup <ID_HOAC_HASH> [--keep-json] [--yes]    Xem trước (mặc định) hoặc xoá hẳn (--yes) video,
                                                  audio.wav và ảnh phân tách sau khi cập nhật Sheet.
  cleanup --all-done [--keep-json] [--yes]        Dọn mọi mục đã có manifest/sheet_row.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac"}
DEFAULT_FONT_WIN = Path("C:/Windows/Fonts/arial.ttf")


def parse_video_id(raw: str) -> str:
    """Trả về ID số TikTok từ chuỗi ID thuần hoặc URL /video/<ID>."""
    text = raw.strip()
    if text.isascii() and text.isdigit():
        return text
    match = re.search(r"/video/([0-9]+)", text)
    if match:
        return match.group(1)
    raise ValueError(f"Không trích xuất được ID số TikTok từ: {raw}")


def tiktok_url(video_id: str) -> str:
    return f"https://www.tiktok.com/@/video/{video_id}"


def build_grid_ranges(duration: float, per_page: int = 30) -> list[tuple[int, int, int, int]]:
    """Chia thời lượng video thành các trang ảnh 1 fps (start, span, cols, rows)."""
    total = max(1, math.ceil(duration))
    pages = []
    for start in range(0, total, per_page):
        span = min(per_page, total - start)
        cols = min(6, max(1, span))
        rows = max(1, math.ceil(span / cols))
        pages.append((start, span, cols, rows))
    return pages


def _font_expr() -> str:
    if DEFAULT_FONT_WIN.is_file():
        escaped = str(DEFAULT_FONT_WIN).replace("\\", "/").replace(":", r"\:")
        return f"fontfile='{escaped}':"
    return ""


def _run_ffmpeg(args: list[str]) -> None:
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", *args]
    subprocess.run(cmd, check=True)


def extract_review_images(video: Path, out: Path, duration: float) -> list[Path]:
    """Tạo bộ ảnh xem nhanh: hook 0-4s, lưới toàn video 1 fps và 3 giây cuối."""
    font = _font_expr()
    created: list[Path] = []

    hook_path = out / "hook_0_4s.jpg"
    hook_len = min(4.0, max(1.0, duration))
    _run_ffmpeg([
        "-i", str(video),
        "-t", f"{hook_len:.2f}",
        "-vf", f"fps=2,scale=360:640,tile=4x2",
        "-frames:v", "1",
        str(hook_path),
    ])
    created.append(hook_path)

    for start, span, cols, rows in build_grid_ranges(duration, per_page=30):
        end = start + span - 1
        grid_path = out / f"grid_{start:02d}_{end:02d}.jpg"
        label = f"{start}+%{{pts\\:flt}}s" if start > 0 else "%{pts\\:hms}"
        _run_ffmpeg([
            "-ss", str(start),
            "-i", str(video),
            "-t", str(span),
            "-vf", (
                f"fps=1,drawtext={font}text='{label}':x=8:y=8:fontsize=24:"
                f"fontcolor=yellow:box=1:boxcolor=black@0.65,scale=270:480,tile={cols}x{rows}"
            ),
            "-frames:v", "1",
            str(grid_path),
        ])
        created.append(grid_path)

    if duration > 4.0:
        tail_start = max(0.0, duration - 3.0)
        tail_path = out / "ending_last3s.jpg"
        _run_ffmpeg([
            "-ss", f"{tail_start:.2f}",
            "-i", str(video),
            "-t", "3.0",
            "-vf", (
                f"fps=2,drawtext={font}text='{tail_start:.1f}+%{{pts\\:flt}}s':x=8:y=8:"
                "fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.65,scale=270:480,tile=3x2"
            ),
            "-frames:v", "1",
            str(tail_path),
        ])
        created.append(tail_path)

    return created


def find_or_download(raw: str, video_id: str, project: Path, no_download: bool = False) -> Path:
    from gon_links import find_by_id

    try:
        return find_by_id(video_id, project)
    except FileNotFoundError:
        if no_download:
            raise
        target_url = raw.strip() if raw.strip().lower().startswith(("http://", "https://")) else tiktok_url(video_id)
        downloader = project / "tiktok_tikwm_downloader.py"
        if not downloader.is_file():
            raise FileNotFoundError(f"Không tìm thấy trình tải TikWM: {downloader}")
        downloads_dir = project / "downloads"
        downloads_dir.mkdir(parents=True, exist_ok=True)
        print(f"[Sheet-Research] Tải video {video_id} qua TikWM...", flush=True)
        subprocess.run(
            [sys.executable, str(downloader), target_url, "-o", str(downloads_dir / "video.mp4")],
            check=True,
        )
        return find_by_id(video_id, project)


def _file_hash20(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()[:20]


def cmd_prepare(args: argparse.Namespace, project: Path = ROOT) -> dict:
    from gon_media import prepare as prepare_media
    from kiem_tra_media import inspect_file

    video_id = parse_video_id(args.source)
    video = find_or_download(args.source, video_id, project, no_download=args.no_download)
    media = inspect_file(video)
    out = project / "out" / "gon" / _file_hash20(video)
    out.mkdir(parents=True, exist_ok=True)

    data = prepare_media(video, out, asr=args.asr)
    shots = data.get("shots", [])
    duration = round(float(shots[-1]["end"]), 2) if shots else 0.0
    images = extract_review_images(video, out, duration)
    audio = out / "audio.wav"

    manifest = {
        "workflow": "sheet-research",
        "video_id": video_id,
        "video_path": str(video),
        "out_dir": str(out),
        "media": media,
        "duration_seconds": duration,
        "shots_count": len(shots),
        "audio": str(audio) if audio.is_file() else "",
        "review_images": [str(p) for p in images],
        "html_generated": False,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _dir_size(path: Path) -> int:
    if path.is_symlink():
        return 0
    if path.is_file():
        return path.stat().st_size
    total = 0
    for child in path.rglob("*"):
        if child.is_file() and not child.is_symlink():
            total += child.stat().st_size
    return total


def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _folder_video_id(folder: Path) -> str:
    for name, key in (("manifest.json", "video_id"), ("sheet_row.json", "id")):
        data = _read_json(folder / name)
        value = str(data.get(key) or "").strip()
        if value:
            return value
    timeline = _read_json(folder / "timeline.json")
    source = str(timeline.get("source") or "")
    match = re.search(r"([0-9]{10,})", source)
    if match:
        return match.group(1)
    report = _read_json(folder / "report.json")
    src = str(report.get("source") or "")
    match = re.search(r"([0-9]{10,})", src)
    return match.group(1) if match else ""


def _folder_is_done(folder: Path) -> bool:
    return (folder / "manifest.json").is_file() or (folder / "sheet_row.json").is_file()


def _matching_downloads(downloads_dir: Path, video_id: str) -> list[Path]:
    if not downloads_dir.is_dir() or not (video_id.isascii() and video_id.isdigit()):
        return []
    pattern = re.compile(rf"(?:.+_)?{video_id}(?: \([0-9]+\))?\.mp4", re.I)
    result = []
    for item in downloads_dir.iterdir():
        if (
            item.is_file()
            and not item.is_symlink()
            and _is_within(item, downloads_dir)
            and pattern.fullmatch(item.name)
        ):
            result.append(item)
    return result


def plan_cleanup(
    project: Path,
    target: str | None = None,
    all_done: bool = False,
    keep_json: bool = False,
) -> dict:
    """Lập danh sách tệp/thư mục sẽ dọn bên trong downloads/ và out/gon/."""
    gon_dir = project / "out" / "gon"
    downloads_dir = project / "downloads"
    delete_dirs: list[Path] = []
    delete_files: list[Path] = []
    matched_ids: set[str] = set()

    if not target and not all_done:
        raise ValueError("Cần chỉ định ID/hash video hoặc --all-done.")

    if target and target.isascii() and target.isdigit():
        matched_ids.add(target)

    if gon_dir.is_dir():
        for folder in sorted(gon_dir.iterdir()):
            if not folder.is_dir() or folder.is_symlink() or not _is_within(folder, gon_dir):
                continue
            vid = _folder_video_id(folder)
            hit = (all_done and _folder_is_done(folder)) or (
                target is not None and (folder.name == target or (vid and vid == target))
            )
            if not hit:
                continue
            if vid:
                matched_ids.add(vid)
            if keep_json:
                for child in sorted(folder.iterdir()):
                    if child.is_symlink() or not child.is_file():
                        continue
                    if child.suffix.lower() in (IMAGE_EXTS | AUDIO_EXTS | {".html"}):
                        delete_files.append(child)
            else:
                delete_dirs.append(folder)

    for vid in sorted(matched_ids):
        delete_files.extend(_matching_downloads(downloads_dir, vid))

    # Loại bỏ trùng lặp nhưng giữ thứ tự ổn định.
    seen_files: set[Path] = set()
    unique_files: list[Path] = []
    for path in delete_files:
        resolved = path.resolve()
        if resolved not in seen_files and (_is_within(path, downloads_dir) or _is_within(path, gon_dir)):
            seen_files.add(resolved)
            unique_files.append(path)

    total_bytes = sum(_dir_size(d) for d in delete_dirs) + sum(_dir_size(f) for f in unique_files)
    return {
        "matched_ids": sorted(matched_ids),
        "keep_json": keep_json,
        "dirs": [str(d) for d in delete_dirs],
        "files": [str(f) for f in unique_files],
        "total_bytes": total_bytes,
    }


def execute_cleanup(plan: dict, project: Path = ROOT) -> dict:
    gon_dir = (project / "out" / "gon").resolve()
    downloads_dir = (project / "downloads").resolve()
    removed_dirs = []
    removed_files = []

    for raw in plan["files"]:
        path = Path(raw)
        if path.exists() and not path.is_symlink() and (_is_within(path, downloads_dir) or _is_within(path, gon_dir)):
            path.unlink()
            removed_files.append(raw)

    for raw in plan["dirs"]:
        path = Path(raw)
        if path.exists() and not path.is_symlink() and _is_within(path, gon_dir):
            shutil.rmtree(path)
            removed_dirs.append(raw)

    return {
        "removed_dirs": removed_dirs,
        "removed_files": removed_files,
        "freed_bytes": plan["total_bytes"],
        "freed_mb": round(plan["total_bytes"] / (1024 * 1024), 2),
    }


def cmd_cleanup(args: argparse.Namespace, project: Path = ROOT) -> dict:
    target = args.target
    if target:
        try:
            target = parse_video_id(target)
        except ValueError:
            pass  # Cho phép truyền mã hash thư mục trong out/gon/
    plan = plan_cleanup(project, target=target, all_done=args.all_done, keep_json=args.keep_json)
    plan["freed_mb_estimate"] = round(plan["total_bytes"] / (1024 * 1024), 2)
    if not args.yes:
        plan["mode"] = "dry-run"
        plan["note"] = "Chưa xoá gì. Thêm --yes để xoá thật sau khi xác nhận đã ghi Google Sheets."
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return plan
    result = execute_cleanup(plan, project)
    result["mode"] = "deleted"
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


def cmd_status(_args: argparse.Namespace, project: Path = ROOT) -> dict:
    gon_dir = project / "out" / "gon"
    downloads_dir = project / "downloads"
    work = []
    if gon_dir.is_dir():
        for folder in sorted(gon_dir.iterdir()):
            if not folder.is_dir():
                continue
            work.append({
                "hash": folder.name,
                "video_id": _folder_video_id(folder),
                "has_manifest": (folder / "manifest.json").is_file(),
                "has_sheet_row": (folder / "sheet_row.json").is_file(),
                "size_mb": round(_dir_size(folder) / (1024 * 1024), 2),
            })
    videos = []
    if downloads_dir.is_dir():
        for item in sorted(downloads_dir.iterdir()):
            if item.is_file() and item.suffix.lower() == ".mp4":
                videos.append({
                    "name": item.name,
                    "size_mb": round(item.stat().st_size / (1024 * 1024), 2),
                })
    payload = {"work_dirs": work, "downloads": videos}
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return payload


def main(argv: list[str] | None = None) -> int:
    os.environ.setdefault("REA_VIDEO_MODELS", str(ROOT / ".cache" / "models"))
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_prep = sub.add_parser("prepare", help="Tải/tìm video, tách cảnh, tạo ảnh và audio.wav (không HTML)")
    p_prep.add_argument("source", help="ID số TikTok hoặc URL video")
    p_prep.add_argument("--no-download", action="store_true", help="Chỉ dùng tệp cục bộ, không tải TikWM")
    p_prep.add_argument("--asr", action="store_true", help="Chép lời cục bộ qua ASR")

    p_clean = sub.add_parser("cleanup", help="Dọn video trong downloads/, audio.wav và ảnh phân tách")
    p_clean.add_argument("target", nargs="?", help="ID số TikTok, URL, hoặc mã hash trong out/gon/")
    p_clean.add_argument("--all-done", action="store_true", help="Dọn mọi mục có manifest.json hoặc sheet_row.json")
    p_clean.add_argument("--keep-json", action="store_true", help="Chỉ xoá video/audio/ảnh, giữ lại .json")
    p_clean.add_argument("--yes", action="store_true", help="Thực thi xoá thật (mặc định chỉ xem trước)")

    sub.add_parser("status", help="Xem dung lượng các thư mục phân tách và video đã tải")

    args = parser.parse_args(argv)
    if args.command == "prepare":
        cmd_prepare(args)
    elif args.command == "cleanup":
        cmd_cleanup(args)
    elif args.command == "status":
        cmd_status(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
