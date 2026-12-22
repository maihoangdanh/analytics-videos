"""Lưu video từ bài đăng công khai hoặc tệp cục bộ vào Videos."""
import argparse
import hashlib
from pathlib import Path
import re
import shutil
from urllib.parse import urlsplit

from gon_links import download, find_by_id, paste_links, show_error, sources
from kiem_tra_media import inspect_file, MediaError

ROOT = Path(__file__).resolve().parent
SITES = ("tiktok.com", "youtube.com", "youtu.be", "facebook.com", "fb.watch",
         "instagram.com", "douyin.com", "x.com", "twitter.com")


def store(path, title, folder):
    status = inspect_file(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()[:16]
    name = re.sub(r"[^\w .-]", "_", title).strip(" .")[:80] or "video"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{name}-{digest}{path.suffix.lower()}"
    if target.exists():
        if not target.samefile(path):
            with target.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest()[:16] != digest:
                    raise FileExistsError(f"Tệp trùng tên đã thay đổi, giữ nguyên {target}")
        print("Đã có", target, status)
        return target
    with path.open("rb") as src, target.open("xb") as dst:
        try:
            shutil.copyfileobj(src, dst)
            dst.flush()
        except BaseException:
            dst.close()
            target.unlink(missing_ok=True)
            raise
    print("Đã lưu", target, status)
    return target


def collect(values, root=ROOT):
    failed = 0
    for i, value in enumerate(dict.fromkeys(sources(values)), 1):
        stage = "Đọc nguồn"
        try:
            if "://" in value:
                host = (urlsplit(value).hostname or "").lower()
                if not any(host == s or host.endswith("." + s) for s in SITES):
                    raise ValueError("Hãy dùng link bài đăng gốc trên nền tảng được hỗ trợ.")
                stage = "Tải bằng yt-dlp"
                path, info = download(value, root/"out"/"downloads")
                title = info.get("title") or info.get("id") or "video"
            elif value.isascii() and value.isdigit():
                path = find_by_id(value, root)
                title = path.stem
            else:
                path = Path(value).resolve(strict=True)
                title = path.stem
            stage = "Lưu vào Videos"
            store(path, str(title), root/"Videos")
        except Exception as exc:
            if isinstance(exc, MediaError):
                stage = "Kiểm tra hình/tiếng"
            print(f"Nguồn {i} ({value.split('?')[0]}) [{stage}] {show_error(exc)}")
            failed += 1
    return failed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="*")
    args = parser.parse_args()
    raise SystemExit(int(bool(collect(args.inputs or paste_links("Tải vào Videos")))))
