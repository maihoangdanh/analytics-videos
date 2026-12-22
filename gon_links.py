"""Nhập link, tải video công khai và tạo bảng so sánh cục bộ."""
import hashlib
from html import escape
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit

from gon_media import read, save
from kiem_tra_media import inspect_file


def sources(inputs):
    for value in inputs:
        if value.lower().startswith(("http://", "https://")):
            yield from value.split()
        elif value.lower().endswith(".txt") and Path(value).is_file():
            for line in Path(value).read_text(encoding="utf-8-sig").splitlines():
                if line.strip() and not line.lstrip().startswith("#"):
                    yield from line.split()
        else:
            yield value


def paste_links(action="Tải và phân tích"):
    import tkinter as tk
    root = tk.Tk()
    root.title("Rea-Video • " + action)
    tk.Label(root, text="Dán link video hoặc ID TikTok đã lưu, mỗi dòng một mục.",
             padx=18, pady=14).pack(anchor="w")
    area = tk.Text(root, width=80, height=12, wrap="word", undo=True)
    area.pack(fill="both", expand=True, padx=18)
    area.focus_set()
    result = []

    def accept():
        result.extend(area.get("1.0", "end").split())
        root.destroy()

    tk.Button(root, text=action, command=accept, padx=16, pady=5).pack(pady=14)
    root.mainloop()
    return result


def public_label(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None:
        raise ValueError("Cần link HTTP(S) không chứa tài khoản hoặc mật khẩu.")
    return parts.hostname + parts.path


def video_folders(project, home=None):
    downloads = (home or Path.home()) / "Downloads"
    return project / "Videos", project / "downloads", downloads, downloads / "downloads"


def find_by_id(post, project, home=None):
    """Resolve an exact numeric ID locally, without contacting a platform."""
    if not re.fullmatch(r"[0-9]+", post):
        raise ValueError("ID phải là dãy số.")
    pattern = re.compile(rf"(?:.+_)?{post}(?: \([0-9]+\))?\.mp4", re.I)
    matches = []
    for folder in video_folders(project, home):
        if folder.is_dir():
            matches.extend(p for p in folder.iterdir() if pattern.fullmatch(p.name)
                           and not p.is_symlink() and p.is_file())
    if not matches:
        raise FileNotFoundError(f"Chưa tìm thấy video có ID {post} trong Videos hoặc Downloads.")
    path = max(matches, key=lambda p: p.stat().st_mtime_ns)
    print(f"Dùng tệp cục bộ: {path}")
    return path


def local_tiktok(url, project, home=None):
    """Match only the exact creator and post ID in a previously saved file."""
    parts = urlsplit(url)
    if parts.hostname not in ("www.tiktok.com", "tiktok.com", "m.tiktok.com"):
        return None
    match = re.fullmatch(r"/@([A-Za-z0-9_.]+)/video/([0-9]+)/?", parts.path)
    if not match:
        return None
    author, post = match.groups()
    for name in (f"video_{post}.mp4", f"{author}_{post}.mp4", f"{post}.mp4"):
        for folder in video_folders(project, home):
            path = folder / name
            if path.is_file() and not path.is_symlink():
                print(f"Dùng tệp cục bộ: {path}")
                return path, dict(title=path.stem, id=post, uploader=author, origin=public_label(url),
                                  extractor="local")
    return None


def download(url, root, refresh=False):
    from yt_dlp import YoutubeDL
    label = public_label(url)
    if not refresh:
        local = local_tiktok(url, root.parent.parent)
        if local:
            return local
    directory = root / hashlib.sha256(url.encode()).hexdigest()[:24]
    directory.mkdir(parents=True, exist_ok=True)
    index = directory / "source.json"
    if index.exists() and not refresh:
        cached = read(index)
        path = directory / Path(cached["file"]).name
        if path.is_file() and path.stat().st_size == cached["size"]:
            return path, cached
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        settings = {
            "outtmpl": str(Path(tmp) / "clip.%(ext)s"),
            "noplaylist": True, "playlistend": 1, "quiet": True, "no_warnings": True,
            "noprogress": True,
            "socket_timeout": 20, "retries": 2, "fragment_retries": 2,
            "cachedir": str(root / "yt-cache"), "overwrites": True,
            "format": "bv*[ext=mp4][vcodec^=avc1]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
            "merge_output_format": "mp4", "ignoreerrors": False,
            "js_runtimes": {"node": {}} if shutil.which("node") else {},
        }
        with YoutubeDL(settings) as ydl:
            info = ydl.extract_info(url, download=False)
            if not info or info.get("_type") in {"playlist", "multi_video"} or "entries" in info:
                raise ValueError("Hãy dùng link của một video cụ thể thay cho trang kênh hoặc danh sách.")
            if info.get("is_live") or info.get("live_status") in ("is_live", "is_upcoming"):
                raise ValueError("Video đang hoặc sắp phát trực tiếp.")
            ydl.process_info(info)
        files = [p for p in Path(tmp).glob("clip.*") if p.suffix.lower() in
                 {".mp4", ".webm", ".mov", ".mkv", ".m4v", ".flv", ".ts", ".avi", ".3gp"}]
        if not files:
            for audio in Path(tmp).glob("clip.*"):
                if audio.suffix.lower() in {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav"}:
                    inspect_file(audio)
        if len(files) != 1 or not files[0].stat().st_size:
            raise ValueError("Không nhận được tệp video hoàn chỉnh.")
        path = directory / files[0].name
        files[0].replace(path)
        record = {k: info.get(k) for k in ("title", "uploader", "channel", "upload_date",
                  "view_count", "like_count", "comment_count", "repost_count", "extractor",
                  "id", "description", "tags")}
        record.update(file=path.name, size=path.stat().st_size, origin=label)
        save(index, record)
        return path, record


def show_error(exc):
    return re.sub(r"https?://\S+", "[link]", str(exc))[:450] or type(exc).__name__


def comparison(root, rows):
    root.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha256(repr([r["source"] for r in rows]).encode()).hexdigest()[:16]
    path = root / f"Tong-hop-{key}.html"
    html = ['''<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>So sánh video</title>
<style>body{font:16px/1.55 system-ui;background:#faf8f3;color:#183e48;margin:4vw}
table{border-collapse:collapse;width:100%}td,th{text-align:left;vertical-align:top;
padding:12px;border-bottom:1px solid #bfcacb}th{background:#183e48;color:white}
a{color:#93394c}small{display:block;overflow-wrap:anywhere}div{overflow:auto}
td:first-child,td:last-child{min-width:220px}</style><h1>So sánh video</h1>''']
    ok = sum("report" in r for r in rows)
    html.append(f"<p>Đã xử lý {ok}/{len(rows)} nguồn. Dấu — chỉ dữ liệu chưa có. Số liệu tại lần tải.</p>")
    html.append("<div><table><tr>" + "".join(f"<th>{k}</th>" for k in
        ("Video và kênh", "Giây", "Cảnh", "Giây/cảnh", "Lượt xem", "Thích", "Bình luận", "Mở đầu và trạng thái")) + "</tr>")
    for r in rows:
        if "report" not in r:
            html.append(f'<tr><td>{escape(r["source"])}</td><td colspan="7">{escape(r["error"])}</td></tr>')
            continue
        report, source = r["report"], r["meta"]
        title = escape(str(source.get("title") or r["source"]))
        by = escape(str(source.get("channel") or source.get("uploader") or r["source"]))
        n, t = r["count"], r["seconds"]
        html.append(f'<tr><td><a href="{report.resolve().as_uri()}">{title}</a><small>{by}</small></td>')
        for value in [round(t, 2), n, round(t/n, 2), source.get("view_count"),
                      source.get("like_count"), source.get("comment_count")]:
            html.append("<td>" + escape(str(value if value is not None else "—")) + "</td>")
        html.append(f'<td>{escape(r["hook"])}<small>{r["done"]}/{n} cảnh có nhận xét</small></td></tr>')
    path.write_text("".join(html) + "</table></div></html>", encoding="utf8")
    return path
