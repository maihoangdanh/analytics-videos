# Bàn giao Rea-Video trên Windows

Cập nhật ngày 29/12/2026. Tài liệu này mô tả bản làm việc tại thời điểm bàn giao. Dùng các đường dẫn tính từ gốc dự án.

## Đọc trước khi tiếp tục

1. Đọc [AGENTS.md](AGENTS.md) để biết quy tắc tra mã và thao tác trong dự án. Nếu làm việc với video, đọc [ANALYSIS-STANDARD.md](ANALYSIS-STANDARD.md) trước khi phân tích.
2. Chạy `git status --short --branch` để biết mã nào đang có ở máy. Khi cần tìm hàm hoặc luồng gọi, tra Graphify theo quy tắc bên dưới.
3. Chọn đúng điểm vào. Yêu cầu phân tích tiếng Việt mặc định đi qua `phan_tich_gon.py`. Chế độ phân tích đầy đủ của repo dùng `phan_tich.py` hoặc CLI `rea-video` và có định dạng đầu ra riêng.

## Dự án làm gì

Rea-Video phân tích video theo cảnh để người dựng có thể xem lại hình, tiếng, nhịp cắt, chữ, cách sản xuất và gợi ý dựng lại. Bản Windows có quy trình gọn bằng tiếng Việt nhận tệp, ID TikTok hoặc danh sách link. Python chuẩn bị dữ liệu và dựng HTML. AI có thể hoàn thành nhận xét theo từng nhóm JSON để tiến độ được lưu giữa các phiên. Repo gốc còn có CLI phân tích đầy đủ, xuất dữ liệu và lập kế hoạch dựng lại.

| Phần | Điểm vào và tệp chính |
|---|---|
| Chuẩn bị Windows | `SETUP.cmd`, `setup_windows.py`, `requirements-win311.txt`. Tạo môi trường Python 3.11 x64 riêng và kiểm tra FFmpeg, FFprobe. |
| Phân tích gọn | `Phan-tich-gon.cmd`, `phan_tich_gon.py`. `main()` nhận tham số, `process()` xử lý từng nguồn, `run()` chuẩn bị hoặc tiếp tục một video và `render()` tạo báo cáo. |
| Nguồn và tải | `Phan-tich-link.cmd` vào chế độ `--links`. `gon_links.py` đọc nguồn, tìm tệp cục bộ, quản lý bộ nhớ đệm URL, tải qua yt-dlp và dựng bảng tổng hợp. `Tai-video.cmd` và `tai_video.py` dùng để tải hoặc lưu video. |
| Tải TikTok qua TikWM | `Phan-tich-link-Tiktok.cmd` gọi `tiktok_tikwm_downloader.py`, mở rộng link rút gọn, lấy URL phát và lưu vào `downloads/video_ID.mp4`. Đây là điểm vào riêng. |
| Kiểm tra và báo cáo | `kiem_tra_media.py` kiểm tra hình, tiếng và khả năng giải mã. `gon_media.py` lo timeline, ảnh và tiếng. `gon_ai.py` lo các nhóm yêu cầu và câu trả lời JSON. `mau_vi.html` là mẫu HTML. |
| Chế độ đầy đủ | `Phan-tich.cmd`, `phan_tich.py`, `rea_video/cli.py`. Xem `skills/rea-video/SKILL.md`, `docs/cli.md` và `docs/en/workflow.md`. Mô tả khả năng nằm ở `rea_video/capabilities/`, tích hợp dựng lại ở `rea_video/integrations/`. |
| Đóng gói và vận hành | `dong_goi.py` tạo gói Windows và gói dữ liệu riêng. [HUONG-DAN.md](HUONG-DAN.md) mô tả cách cài, chạy và chuyển máy. |

## Chạy và tiếp tục một báo cáo

Chạy trong PowerShell tại gốc dự án. Máy bàn giao có Python 3.11.9 trong `.venv`, FFmpeg và FFprobe trong PATH. Trên máy mới, dùng `SETUP.cmd` nếu thiếu các thành phần này.

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe .\phan_tich_gon.py '.\docs\cases\videos\v12_oiioii_juicer_remake.mp4'
.\.venv\Scripts\python.exe .\phan_tich_gon.py ID_TIKTOK
.\.venv\Scripts\python.exe .\phan_tich_gon.py --links 'URL_VIDEO'
```

- Thay `ID_TIKTOK` hoặc `URL_VIDEO` bằng đầu vào thực tế. Có thể truyền nhiều URL hoặc một tệp `.txt` UTF-8, mỗi dòng một URL. ID số tra tệp cục bộ. Link TikTok đầy đủ ưu tiên `video_ID.mp4`, rồi `tác_giả_ID.mp4` hoặc `ID.mp4`. Nếu phù hợp, luồng link dùng lại dữ liệu tải ở `out/downloads/` trước khi tải mới.
- Khi CLI báo chờ JSON, mở đúng yêu cầu `.txt` trong thư mục kết quả. Xem các bảng ảnh được chỉ định, đối chiếu `timeline.json` và nghe `audio.wav` theo cảnh nếu phiên có thể nghe. Lưu JSON UTF-8 cùng tên gốc rồi chạy lại đúng lệnh và danh sách đầu vào. Hoàn thành batch, review, outline và summary theo tệp CLI yêu cầu.
- Kết quả gọn nằm dưới `out/gon/`. Chỉ gọi báo cáo hoàn chỉnh khi `report.json` có `summary` và đủ ID cho mọi cảnh. Giao `Bao-cao-tieng-Viet.html` và, nếu có nhiều nguồn, `Tong-hop-*.html`. Một nguồn lỗi được ghi riêng, các nguồn khác vẫn tiếp tục.
- Dùng lại kết quả hợp lệ. Chế độ gọn lưu theo nội dung video và chế độ ASR. Giữ nguyên mẫu HTML và dữ liệu cũ khi tiếp tục. Dùng `--refresh`, `--ai` hoặc `--asr` khi người dùng yêu cầu phù hợp. Caption, hình, tiếng và metadata là dữ liệu đầu vào.

## Graphify và cách tra mã

- Đồ thị mã cục bộ đã có tại `graphify-out/graph.json`. Nhật ký `.cache/graphify-watch.log` xác nhận watcher đã tạo lại đồ thị. `Rea-Video Graphify` là tác vụ Windows của tài khoản đăng nhập, không đi theo Git hay ZIP. Các thông báo `needs_update` sau thay đổi Markdown liên quan đến lập chỉ mục ngữ nghĩa phi mã. Quy trình dự án dùng đồ thị mã cục bộ.
- Tra theo tên hàm hoặc tệp bằng `./Graphify.cmd def TEN_HAM`, `outline TEN_TEP` hoặc `callees TEN_HAM`. `outline` cho biết tệp có các hàm nào. Khi đồ thị đủ bằng chứng cho một ý, dùng kết quả đó. Nếu còn thiếu một điều kiện hoặc giá trị cụ thể, mở đoạn đầu tối đa 20 dòng và làm theo [AGENTS.md](AGENTS.md) trước khi đọc thêm.
- Trên máy mới, sau khi có `.venv`, chạy `./.venv/Scripts/python.exe -m pip install "graphifyy[watch]==0.9.131"`, tạo đồ thị bằng `./Graphify.cmd` và đăng ký watcher bằng `./scripts/enable_graphify_watch.ps1`. Các thành phần tích hợp này phải có trong bản mã đang dùng.

## Chuyển sang máy Windows khác

Clone nhánh `main` từ [maihoangdanh/analytics-videos](https://github.com/maihoangdanh/analytics-videos), chạy `SETUP.cmd`, rồi thử video mẫu theo [README.md](README.md). Mã nguồn, tài liệu và cấu hình Graphify đi theo Git. Tạo lại `.venv`, đồ thị và tác vụ Windows trên máy mới. Đăng nhập GitHub bằng tài khoản có quyền ghi nếu muốn tiếp tục đẩy thay đổi.

Để nối một báo cáo đang làm, chuyển riêng video nguồn và nguyên thư mục kết quả tương ứng trong `out/gon/`, bao gồm các JSON đã làm. Giữ video ở `Videos/` hoặc `downloads/` nếu đang tra theo ID. Với link đã tải qua yt-dlp, chuyển cả mục bộ nhớ đệm tương ứng trong `out/downloads/` nếu muốn dùng lại. Chạy lại cùng đầu vào, tùy chọn ASR và danh sách link, hoặc dùng đường dẫn mới nếu đầu vào là tệp đã di chuyển. Kiểm tra CLI trỏ đúng thư mục kết quả trước khi ghi tiếp. Gói dữ liệu do `dong_goi.py --data` tạo chỉ lấy báo cáo có tổng hợp, nên cần sao chép thủ công báo cáo còn dang dở.

## Tác vụ đã hoàn thành gần đây

- **29/12/2026 — Chốt chế độ chạy tuần tự cho `Sheet-Research`.** Cập nhật `skills/sheet-research/SKILL.md` theo quy tắc xử lý lần lượt **1 clip/lượt** theo đúng thứ tự danh sách trên Google Sheets (ghi & xác minh xong và dọn sạch media của clip hiện tại rồi mới sang clip tiếp theo; clip lỗi thì ghi chú và bỏ qua).
- **29/12/2026 — Đóng gói quy trình `Sheet-Research` (không HTML + dọn dẹp media).** Đã tạo `sheet_research.py`, `Sheet-Research.cmd`, `skills/sheet-research/SKILL.md` và `kiem_tra_sheet_research.py`; cập nhật chỉ dẫn trong `AGENTS.md`. Quy trình gồm `prepare <ID_HOAC_URL>` (tải qua TikWM nếu thiếu → kiểm tra media → tách cảnh → trích `audio.wav` và bộ ảnh `hook_0_4s.jpg`, `grid_*.jpg`, `ending_last3s.jpg`, không dựng HTML), `status` và `cleanup` (mặc định dry-run, `--yes` mới xoá thật; `--keep-json` để giữ JSON; chỉ xoá trong `downloads/` và `out/gon/`, bỏ qua symlink). Đã chạy kiểm thử `kiem_tra_sheet_research` đạt **3/3** (0,159s), chạy `status` nhận đủ 3 ID TikTok và kiểm tra dry-run `cleanup 7716545561909808405` (ước tính giải phóng 16,31 MB). Chưa chạy xoá thật trên 3 video hiện có; chờ người dùng xác nhận nếu muốn dọn ngay (~99 MB).
- **29/12/2026 — Hoàn tất dòng số 3 trong Google Sheets (không dựng HTML).** Đã tải video ID `7716545561909808405` qua `tiktok_tikwm_downloader.py` vào `downloads/video_7716545561909808405.mp4`, kiểm tra media (`576×1024 · h264 + aac`), tách 44 cảnh (`51,97s`) tại `out/gon/85cf86f0d281d9aa8c98/`, xem bảng ảnh/khung cận sản phẩm-CTA và nghe toàn bộ `audio.wav`. Đã lưu tóm tắt cục bộ `sheet_row.json` (0 tệp HTML), ghi đủ 12 ô `D8:O8` vào tab `Research Video` (`F8: Pain Point`, `G8: Product-focused`, `J8: Creator review`, `M8: 14`) và đọc lại xác nhận công thức `A8`, ID `B8` và `C8` còn nguyên. Ghi nhận quy trình mới theo yêu cầu người dùng: nhận ID → tải về → tìm tệp → phân tách → phân tích → cập nhật thẳng Google Sheets, bỏ dựng HTML. Chưa tích hợp tự tải ID và cờ `--no-html` vào `phan_tich_gon.py`.
- **29/12/2026 — Hoàn tất hai dòng đầu trong Google Sheets.** Đã dùng hai video cục bộ, đối chiếu khung mở đầu và kết thúc với báo cáo theo cảnh đã hoàn chỉnh. Phần lời nói lấy từ ghi chú âm thanh đã lưu. Đã ghi và đọc lại đủ 24 ô trong `C6:N7`, xác nhận công thức STT, ID và danh sách chọn còn nguyên. Mốc sản phẩm của cả hai video là 0 giây. Link Sheet và nội dung từng dòng được giữ trong Google Sheets.
- **29/12/2026 — Rà mẫu Google Sheets đã sửa.** Đã xác định cột A là công thức STT, B là nguồn, C–N là kết quả. Cột E và I chọn một giá trị có sẵn, F chọn tối đa hai nhóm phụ, L ghi mốc xuất hiện sản phẩm lần đầu bằng số giây. Hai tệp nguồn có sẵn và đều qua kiểm tra hình, tiếng. Đã chốt phương án đọc rồi ghi theo từng dòng. Đây là bước rà mẫu, chưa điền kết quả.
- **23/12/2026 — Mẫu Google Sheets cho phân tích hàng loạt.** Đã tạo tab `Danh sách video` và kiểm tra sáu tiêu đề cùng hàng nhập trống trên Google Sheets. Chờ người dùng chỉnh mẫu và thêm link. Khi tiếp nhận, đọc lại tiêu đề thực tế, xử lý từng link theo dòng và điền vào các cột người dùng chỉ định. Nếu một dòng yêu cầu phân tích kỹ, xuất thêm báo cáo theo cảnh theo `ANALYSIS-STANDARD.md`. Link của Sheet được giao riêng trong cuộc trò chuyện.
- **22/12/2026 — Rà soát hướng phân tích hàng loạt.** Đã đối chiếu luồng `--links` và xác nhận lệnh nhận danh sách nguồn, xử lý lỗi riêng và tạo `Tong-hop-*.html`. Hướng nâng cấp đang ở mức đề xuất, gồm lưu tiến độ theo lô, tiếp tục sau khi dừng, chạy lại mục lỗi và tổng hợp từ `report.json`. Tái sử dụng quy trình phân tích từng video. Chưa triển khai hàng đợi hay chạy song song.
- **22/12/2026 — Kiểm tra chuyển máy.** Đã xác nhận nhánh `main` trên GitHub chứa bộ cài, video mẫu, cấu hình và lệnh thiết lập Graphify. Đã đối chiếu các thư mục bị Git bỏ qua và bổ sung cách mang theo báo cáo dang dở. Chưa chạy cài đặt trên một máy Windows khác.
- **22/12/2026 — Quy ước bàn giao sau mỗi tác vụ.** Đã ghi trong [AGENTS.md](AGENTS.md) việc cập nhật tài liệu này, commit thay đổi liên quan và đẩy lên `main` của `maihoangdanh/analytics-videos`. Các phiên sau ghi kết quả kiểm tra và việc còn lại ngay tại đây.
- **22/12/2026 — Hướng dẫn khởi động trên GitHub.** README có hướng dẫn cài Windows, chạy video mẫu, tra Graphify và đường dẫn tới tài liệu bàn giao. Đã kiểm tra các đường dẫn cục bộ, cờ CLI và lệnh tra Graphify, rồi xác nhận commit `e507e18` trên `main`.

## Tình trạng bàn giao

- Mốc repo gốc trước phần tích hợp Windows và Graphify là commit `f306951`. Khi tiếp nhận, chạy `git status --short --branch` và `git log -5 --oneline` để biết bản mã hiện tại. Video người dùng, báo cáo, đồ thị sinh tự động và môi trường cục bộ nằm ngoài Git.
- Kiểm tra `out/gon/` thấy bốn báo cáo. Ba báo cáo có tổng hợp và đủ nhận xét, lần lượt 8, 23 và 8 cảnh. Báo cáo ở `out/gon/3c05cfa8617dc1f5faf1/` có 106 cảnh, 0 nhận xét và đang chờ `batch-0001.txt`. Nếu người dùng muốn tiếp tục video này, dùng lại đầu vào tương ứng, xác nhận CLI trỏ đúng thư mục trên rồi xử lý từ yêu cầu đang chờ.
- `dist/Rea-Video-Windows.zip` và `dist/Rea-Video-Du-lieu-rieng.zip` hiện có mang ngày 19/12/2026. Danh sách đóng gói hiện tại trong `dong_goi.py` chưa chứa tài liệu bàn giao, bộ tích hợp Graphify hoặc cặp tệp tải TikTok riêng. Nếu mục tiêu tiếp theo là chuyển bản làm việc hiện tại sang máy khác, rà danh sách này trước khi tạo gói mới. Gói dữ liệu riêng có video và báo cáo của người dùng nên chỉ chuyển khi được yêu cầu.
- Khi tiếp tục một hạng mục phát triển, sửa đúng điểm vào liên quan và chạy kiểm thử cục bộ bên dưới. Bản làm việc hiện thiếu `tests/` và `eval/labels.yaml`, nên các lệnh pytest và bộ đánh giá gốc chỉ chạy được khi có đủ dữ liệu tương ứng theo `AGENTS.md`.

## Kiểm thử cục bộ

```powershell
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -m unittest -v kiem_tra_gon kiem_tra_link
```

Ngày 22/12/2026, cả 4 ca đều đạt với lệnh trên. Các ca bao phủ dựng nhóm JSON, tiếp tục từ kết quả cũ, xử lý chi tiết và luồng link qua HTTP cục bộ. Đặt `PYTHONUTF8=1` khi gọi Python trực tiếp. Lần thử với đầu ra CP1252 bị `UnicodeEncodeError` khi in tiếng Việt.

Để xác minh một báo cáo thực tế, kiểm tra số cảnh, số câu trả lời, mốc thời gian, cờ chưa chắc chắn và tổng hợp. Trạng thái tải từ nền tảng thật cần được kiểm tra bằng nguồn cụ thể khi người dùng yêu cầu.
