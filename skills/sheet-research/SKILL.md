---
name: sheet-research
description: Quy trình nghiên cứu video TikTok điền thẳng vào Google Sheets (không dựng HTML) và dọn dẹp video, audio.wav, ảnh phân tách sau khi hoàn tất.
---

# Sheet-Research — Nghiên cứu Video → Google Sheets

Quy trình xử lý **tuần tự từng clip một** theo đúng thứ tự danh sách trên Google Sheets (từ dòng đầu đến dòng cuối chưa có kết quả; không tải hoặc mở song song nhiều clip):
**Đọc Sheet → Lấy 1 ID trống tiếp theo → Tải/tìm video → Phân tách (không HTML) → Xem ảnh & nghe tiếng → Ghi & xác minh Sheet → Dọn sạch media của clip đó → Sang clip kế tiếp.**

Nếu một clip bị lỗi (xoá, riêng tư, lỗi tải/media), ghi chú lỗi để báo lại cuối lượt rồi chuyển sang clip tiếp theo trong danh sách.

## 1. Đọc cấu trúc bảng tính đích

Dùng plugin Google Sheets (`gsheets`) để xác nhận:
- Tên tab đích và dòng trống cần điền.
- Công thức STT (giữ nguyên, không ghi đè), cột ID video, cột Link video tự sinh.
- Danh sách chọn bắt buộc (`strict`) ở các cột phân loại bằng `gsheets readonly inspect-cell`.

## 2. Chuẩn bị dữ liệu phân tách (không dựng HTML)

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe .\sheet_research.py prepare ID_VIDEO
```

Lệnh tự làm các việc sau và in ra `manifest.json`:
1. Tìm tệp cục bộ qua `gon_links.find_by_id()`; nếu thiếu thì tự gọi `tiktok_tikwm_downloader.py` tải về `downloads/video_<ID>.mp4`.
2. Kiểm tra hình và tiếng qua `kiem_tra_media.inspect_file()`.
3. Tách cảnh qua `gon_media.prepare()` và trích `audio.wav` (16 kHz mono).
4. Tạo bộ ảnh xem nhanh trong `out/gon/<hash>/`: `hook_0_4s.jpg`, `grid_*.jpg` (1 fps, 30 giây/trang) và `ending_last3s.jpg`.
5. **Không dựng HTML.**

## 3. Phân tích có bằng chứng

- Xem toàn bộ `hook_0_4s.jpg`, `grid_*.jpg`, `ending_last3s.jpg`. Khi cần xác định chính xác giây lộ sản phẩm hoặc chữ nhỏ, trích thêm khung cận từ video gốc bằng FFmpeg.
- Nghe `audio.wav` để ghi đúng lời thoại, điểm nhấn và âm thanh thực tế. Không đoán nếu chưa nghe được.
- Áp dụng tiêu chí bằng chứng trong `ANALYSIS-STANDARD.md`: tách lời quảng cáo khỏi thông tin đã kiểm chứng, không bịa lượt xem/tỷ lệ giữ chân.

## 4. Ghi trực tiếp và xác minh Google Sheets

- Ghi duy nhất dải cột kết quả của dòng đang xử lý bằng `gsheets mutate batch` (JSON UTF-8, khóa `data`).
- Giữ nguyên cột công thức STT, ID và Link tự sinh.
- Đọc lại toàn bộ dòng vừa ghi bằng `gsheets readonly read` và `--value-render-option FORMULA` để xác nhận công thức, dropdown và nội dung.

## 5. Dọn dẹp video, audio và ảnh phân tách

Chỉ chạy sau khi đã xác minh dòng Google Sheets ghi thành công.

Xem trước (an toàn, chưa xoá thật):
```powershell
.\.venv\Scripts\python.exe .\sheet_research.py cleanup ID_VIDEO
```

Xoá hẳn video trong `downloads/`, `audio.wav`, toàn bộ ảnh phân tách và thư mục tạm `out/gon/<hash>/`:
```powershell
.\.venv\Scripts\python.exe .\sheet_research.py cleanup ID_VIDEO --yes
```

Tùy chọn hữu ích:
- `--keep-json`: chỉ xoá video, `audio.wav`, ảnh phân tách (và `.html` nếu có), giữ lại các tệp `.json`.
- `--all-done`: dọn toàn bộ mục có `manifest.json` hoặc `sheet_row.json` trong `out/gon/`.
- `status`: kiểm kê dung lượng các thư mục tạm trong `out/gon/` và tệp `.mp4` trong `downloads/`.

Lưu ý an toàn: `cleanup` chỉ tác động bên trong `downloads/` và `out/gon/` của dự án, từ chối symlink và không tự đụng vào thư mục `Videos/` hay `Downloads` cá nhân của Windows.
