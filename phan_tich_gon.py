"""Tạo báo cáo tiếng Việt từ video, các nhóm JSON và một mẫu cố định."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path

from gon_media import prepare, read, save
from gon_ai import analyze
from kiem_tra_media import inspect_file, MediaError
from tai_video import store
from gon_links import comparison, download, find_by_id, paste_links, public_label, show_error, sources

ROOT = Path(__file__).resolve().parent


def encode(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def render(video, folder, meta, answers, summary, note=""):
    embedded = video.suffix.lower() == ".mp4" and video.stat().st_size <= 32 * 1024**2
    source = encode(video, "video/mp4") if embedded else video.resolve().as_uri()
    data = dict(meta, answers=answers, summary=summary, note=note, embedded=embedded)
    save(folder / "report.json", data)
    data["shots"] = [dict(s, images=[encode(folder/f"f{n}.jpg", "image/jpeg")
                                     for n in s["frames"]]) for s in meta["shots"]]
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    template = (ROOT / "mau_vi.html").read_text(encoding="utf8")
    html = template.replace("__SOURCE__", source).replace("__DATA__", payload)
    report = folder / "Bao-cao-tieng-Viet.html"
    tmp = report.with_suffix(".tmp")
    tmp.write_text(html, encoding="utf8")
    tmp.replace(report)
    return report


def run(video, asr=False, client=None, origin=None):
    video = video.resolve(strict=True)
    if origin:
        video = store(video, str(origin.get("title") or origin.get("id") or "video"), ROOT/"Videos")
    else:
        print(inspect_file(video))
    with video.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()[:20]
    folder = ROOT / "out" / "gon" / (digest + ("-asr" if asr else ""))
    folder.mkdir(parents=True, exist_ok=True)
    print(folder, flush=True)
    timeline = folder / "timeline.json"
    meta = read(timeline) if timeline.exists() else prepare(video, folder, asr)
    meta["source"] = (origin or {}).get("title") or video.name
    if origin:
        meta["platform"] = {k: v for k, v in origin.items() if k not in ("description", "tags")}
    note = folder / "note.txt"
    answers, summary = analyze(video, folder, meta, client)
    report = render(video, folder, meta, answers, summary,
                    note.read_text(encoding="utf8") if note.exists() else "")
    print(f"{len(answers)}/{len(meta['shots'])} cảnh có nhận xét. {report}")
    return report


def process(inputs, asr=False, client=None, refresh=False, links_only=False):
    rows = []
    items = list(dict.fromkeys(sources(inputs)))
    for i, value in enumerate(items, 1):
        row = {"source": value.split("?")[0]}
        rows.append(row)
        stage = "Đọc nguồn"
        try:
            origin = {}
            if value.lower().startswith(("http://", "https://")):
                row["source"] = public_label(value)
                print(f"[{i}/{len(items)}] {row['source']}", flush=True)
                stage = "Tải bằng yt-dlp"
                video, origin = download(value, ROOT / "out" / "downloads", refresh)
            elif value.isascii() and value.isdigit():
                stage = "Tìm video theo ID"
                video = find_by_id(value, ROOT)
            elif links_only or "://" in value:
                raise ValueError("Cần link HTTP hoặc HTTPS.")
            else:
                video = Path(value)
            stage = "Lưu và phân tích"
            report = run(video, asr, client, origin)
            data = read(report.parent / "report.json")
            row.update(report=report, meta=origin, count=len(data["shots"]),
                       seconds=data["shots"][-1]["end"], done=len(data["answers"]),
                       hook=(data["summary"] or {}).get("hook", "Chờ phân tích nội dung"))
        except Exception as exc:
            if isinstance(exc, MediaError):
                stage = "Kiểm tra hình/tiếng"
            row["error"] = f"[{stage}] {show_error(exc)}"
            print(f"Lỗi nguồn {i}: {row['error']}", flush=True)
    if not rows:
        return None, 0
    page = (rows[0]["report"] if len(rows) == 1 and "report" in rows[0]
            else comparison(ROOT / "out" / "gon", rows))
    return page, sum("error" in r for r in rows)


def main():
    os.environ.setdefault("REA_VIDEO_MODELS", str(ROOT / ".cache" / "models"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("videos", nargs="*", help="Video, ID TikTok cục bộ, link hoặc danh sách .txt")
    parser.add_argument("--links", action="store_true", help="Dán một hoặc nhiều link")
    parser.add_argument("--refresh", action="store_true", help="Tải lại video và số liệu nền tảng")
    parser.add_argument("--ai", action="store_true", help="Gửi ảnh và văn bản đến mô hình đã cấu hình")
    parser.add_argument("--asr", action="store_true", help="Chép lời cục bộ, lần đầu cần tải mô hình")
    parser.add_argument("--open", action="store_true", help="Mở báo cáo trên Windows")
    args = parser.parse_args()
    if not args.videos and args.links:
        args.videos = paste_links()
    elif not args.videos:
        from tkinter import Tk, filedialog
        root = Tk()
        root.withdraw()
        args.videos = list(filedialog.askopenfilenames(initialdir=ROOT/"Videos"))
        root.destroy()
    client = None
    if args.ai:
        from rea_video.vlm import make_client
        if os.getenv("REA_VLM_READER"):
            parser.error("Hãy dùng cấu hình API thay vì REA_VLM_READER.")
        client = make_client()
        if client is None:
            parser.error("Cần REA_VLM_BASE_URL, REA_VLM_MODEL, REA_VLM_API_KEY hoặc GEMINI_API_KEY.")
    report, failed = process(args.videos, args.asr, client, args.refresh, args.links)
    if report:
        print(f"Kết quả: {report}")
        if args.open:
            os.startfile(report)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
