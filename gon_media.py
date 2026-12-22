"""Tách cảnh và tạo gói dữ liệu cục bộ. Không gọi mô hình từ xa."""
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from rea_video.media import video_info, iter_frames
from rea_video.shots import build_track, detect_shots


def save(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf8")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def choose(track, shot):
    a, b = shot.start_frame, shot.end_frame
    picks = {a, b - 1, (a + b - 1) // 2}
    diff = track.pix_diff[a + 1:b]
    if len(diff):
        # One extra frame near the strongest movement in each 3 s window.
        step = max(1, round(track.fps * 3))
        for j in range(0, len(diff), step):
            part = diff[j:j + step]
            peak = a + 1 + j + int(np.argmax(part))
            if part.max() > .035 and min(abs(peak - p) for p in picks) > track.fps * .12:
                picks.add(peak)
    picks.update(range(a, b, max(1, round(track.fps * 5))))
    picks.update(int(i) for i in shot.beats if a <= i < b)
    return sorted(picks)


def prepare(video, folder, asr=False):
    info = video_info(video)
    track = build_track(str(video), info)
    shots = detect_shots(track)
    if not shots:
        raise ValueError("Không đọc được cảnh nào.")
    audio = folder / "audio.wav"
    lines = []
    status = "Không có âm thanh"
    if info.has_audio:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video),
                        "-vn", "-ac", "1", "-ar", "16000", str(audio)], check=True)
        status = "Đã tách âm thanh, chưa nhận dạng lời"
        if asr:
            from rea_video.speech import transcribe
            transcript = transcribe(audio)
            save(folder / "speech.json", transcript)
            lines = transcript.get("lines", [])
            status = "Lời thoại máy nhận dạng, cần kiểm tra" if lines else "Chưa nhận dạng được lời"
    rows, wanted = [], set()
    for i, shot in enumerate(shots, 1):
        picks = choose(track, shot)
        wanted.update(picks)
        rows.append(dict(id=i, start=round(shot.start, 6), end=round(shot.end, 6),
                         frames=picks, times=[round(shot.t(n), 4) for n in picks],
                         transition=shot.transition_in,
                         speech=[x["text"] for x in lines if x["end"] > shot.start and x["start"] < shot.end]))
    del track, shots
    for n, frame in enumerate(iter_frames(str(video), info, 320)):
        if n in wanted:
            (folder / f"f{n}.jpg").write_bytes(cv2.imencode(".jpg", frame)[1].tobytes())
            wanted.remove(n)
    if wanted:
        raise ValueError("Thiếu ảnh khi giải mã video.")
    data = dict(source=video.name, fps=info.fps, width=info.width, height=info.height,
                audio=status, shots=rows)
    save(folder / "timeline.json", data)
    return data


def sheets(folder, rows, extra=False):
    """Each JPEG holds at most 12 labelled frames, in chronological order."""
    from PIL import Image, ImageDraw
    cells = []
    for row in rows:
        if extra:
            times = np.linspace(row["start"], row["end"], 10, endpoint=False)[1::2]
            for k, t in enumerate(times):
                cells.append((row["id"], t, folder / f"extra{row['id']}-{k}.jpg"))
        else:
            cells.extend((row["id"], t, folder / f"f{n}.jpg")
                         for n, t in zip(row["frames"], row["times"]))
    paths = []
    for j in range(0, len(cells), 12):
        group = cells[j:j+12]
        cols = min(len(group), 4)
        size = 360 if extra else 248
        board = Image.new("RGB", (cols * size, ((len(group)+cols-1)//cols)*(size+20)), "#12232c")
        draw = ImageDraw.Draw(board)
        for k, (num, t, path) in enumerate(group):
            x, y = k % cols * size, k // cols * (size+20)
            with Image.open(path) as pic:
                pic.thumbnail((size, size))
                board.paste(pic, (x+(size-pic.width)//2, y))
            draw.text((x+6, y+size), f"#{num}   {t:.3f}s", fill="white")
        name = folder / f"{'detail' if extra else 'grid'}-{rows[0]['id']}-{j//12}.jpg"
        board.save(name, quality=90)
        paths.append(name)
    return paths


def detail(video, folder, row):
    from rea_video.media import extract_frame
    for k, t in enumerate(np.linspace(row["start"], row["end"], 10, endpoint=False)[1::2]):
        extract_frame(video, float(t), folder / f"extra{row['id']}-{k}.jpg", width=480)
    return sheets(folder, [row], True)
