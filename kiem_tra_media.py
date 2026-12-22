"""Kiểm tra tệp trước khi lưu và phân tích."""
import json
import subprocess


class MediaError(ValueError):
    pass


def inspect_file(path):
    source = str(path.resolve())
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", source],
                           capture_output=True, timeout=60)
    if probe.returncode:
        raise MediaError("FFprobe không đọc được tệp. " + probe.stderr.decode(errors="replace")[-240:])
    streams = json.loads(probe.stdout).get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video" and s.get("width")
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if not video:
        raise MediaError("Thiếu hình. " + ("Tệp chỉ có âm thanh." if audio else "Không có luồng phát."))
    if not audio:
        raise MediaError("Thiếu tiếng. Tệp chỉ có luồng hình.")
    if all(s.get("duration") not in (None, "N/A") for s in (video, audio)):
        v, a = float(video["duration"]), float(audio["duration"])
        if abs(v-a) > max(1, max(v, a)*0.02):
            raise MediaError(f"Lệch thời lượng. Hình {v:.2f}s, tiếng {a:.2f}s.")
    result = subprocess.run([
        "ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror",
        "-abort_on", "empty_output_stream", "-i", source,
        "-map", f"0:{video['index']}", "-map", f"0:{audio['index']}",
        "-af", "astats=measure_perchannel=none:measure_overall=Peak_level",
        "-f", "null", "-"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, encoding="utf8", errors="replace")
    if result.returncode:
        raise MediaError("FFmpeg không giải mã được trọn tệp. " + result.stderr[-320:])
    if "Peak level dB: -inf" in result.stderr:
        raise MediaError("Có luồng tiếng nhưng toàn bộ âm thanh im lặng.")
    return f"{video['width']}×{video['height']} · {video['codec_name']} + {audio['codec_name']}"
