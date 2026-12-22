import argparse
import os
import re
import sys
from urllib.parse import urljoin
import requests

TIKWM_API_URL = "https://www.tikwm.com/api/"


def resolve_url(url: str, headers: dict, timeout: int = 20) -> str:
    """Mở rộng link rút gọn (vt.tiktok.com, vm.tiktok.com...) nếu cần."""
    try:
        resp = requests.get(url, headers=headers, allow_redirects=True, timeout=timeout)
        return resp.url or url
    except requests.RequestException:
        return url


def extract_video_id_from_url(url: str) -> str:
    match = re.search(r"/video/(\d+)", url)
    return match.group(1) if match else ""


def fetch_tikwm_play_url(tiktok_url: str, prefer_wm: bool = False, timeout: int = 25) -> tuple[str, dict]:
    """
    Gọi API TikWM để lấy link play (mặc định ưu tiên `play`, fallback `wmplay`).
    """
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.tikwm.com/",
    }

    payload = {"url": tiktok_url, "hd": 1}
    resp = requests.post(TIKWM_API_URL, data=payload, headers=headers, timeout=timeout)
    resp.raise_for_status()
    result = resp.json()

    if result.get("code") != 0 or not isinstance(result.get("data"), dict):
        msg = result.get("msg") or "Không phân tích được link qua TikWM."
        raise RuntimeError(f"TikWM lỗi: {msg}")

    data = result["data"]
    order = ["wmplay", "play"] if prefer_wm else ["play", "wmplay"]

    play_url = ""
    for key in order:
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            play_url = urljoin(TIKWM_API_URL, val.strip())
            break

    if not play_url:
        raise RuntimeError("TikWM không trả về trường play/wmplay.")

    return play_url, data


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", name).strip()
    return cleaned[:80] if cleaned else "tiktok_video"


def download_video(video_url: str, output_path: str, timeout: int = 60) -> None:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Referer": "https://www.tikwm.com/",
        "Accept": "*/*",
        "Range": "bytes=0-",
    }

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with requests.get(video_url, headers=headers, stream=True, timeout=timeout) as resp:
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "")
        if "text/html" in content_type:
            raise RuntimeError("Server trả về HTML thay vì file video.")

        total_size = int(resp.headers.get("Content-Length", 0))
        downloaded = 0

        with open(output_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=1024 * 256):
                if not chunk:
                    continue
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    pct = downloaded * 100 / total_size
                    print(f"\rĐang tải: {pct:.1f}% ({downloaded}/{total_size} bytes)", end="")
                else:
                    print(f"\rĐã tải: {downloaded} bytes", end="")

    print(f"\nHoàn tất! Đã lưu tại: {os.path.abspath(output_path)}")


def build_output_path(output_arg: str, video_id: str, author: str) -> str:
    video_id = sanitize_filename(video_id) or "tiktok"
    author = sanitize_filename(author)
    id_filename = f"{author}_{video_id}.mp4" if author else f"{video_id}.mp4"

    if not output_arg.strip():
        return os.path.join("downloads", id_filename)

    raw_out = output_arg.strip()
    if raw_out.endswith(("/", "\\")) or os.path.isdir(raw_out):
        return os.path.join(raw_out, id_filename)

    root, ext = os.path.splitext(raw_out)
    ext = ext or ".mp4"
    # Nếu người dùng truyền tên chung chung như video.mp4 thì gắn ID video vào
    if os.path.basename(root).lower() in ("video", "tiktok_video", "output"):
        return f"{root}_{video_id}{ext}"
    if video_id not in os.path.basename(root):
        return f"{root}_{video_id}{ext}"
    return f"{root}{ext}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Phân tích link TikTok qua TikWM (play) và tải video về máy."
    )
    parser.add_argument("url", nargs="?", help="Link video TikTok (hoặc dán khi chạy)")
    parser.add_argument("-o", "--output", default="", help="Thư mục hoặc đường dẫn file .mp4 đầu ra")
    parser.add_argument(
        "--wm",
        action="store_true",
        help="Dùng wmplay thay vì play mặc định",
    )
    args = parser.parse_args()

    raw_url = (args.url or input("Nhập link TikTok: ")).strip()
    if not raw_url:
        print("Chưa nhập link TikTok.", file=sys.stderr)
        sys.exit(1)

    headers = {"User-Agent": "Mozilla/5.0"}
    expanded_url = resolve_url(raw_url, headers=headers)
    print(f"Đang phân tích qua TikWM: {expanded_url}")

    play_url, data = fetch_tikwm_play_url(expanded_url, prefer_wm=args.wm)
    video_id = str(data.get("id") or extract_video_id_from_url(expanded_url) or "tiktok")
    author = str((data.get("author") or {}).get("unique_id") or "")
    output_path = build_output_path(args.output, video_id, author)

    print(f"Link play: {play_url}")
    download_video(play_url, output_path)


if __name__ == "__main__":
    main()
