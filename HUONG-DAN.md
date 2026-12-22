# Phân tích video trên Windows

## Chuyển sang máy Windows x64 khác

1. Giải nén `Rea-Video-Windows.zip` vào một thư mục mới có quyền ghi. Nên dùng đường dẫn ngắn như `D:\CongCu`. Không chạy trực tiếp trong ZIP. Nếu cần mang theo video và báo cáo của mình, giải nén thêm `Rea-Video-Du-lieu-rieng.zip` vào cùng thư mục cha. Hai gói đều có thư mục gốc `Rea-Video`.
2. Vào `Rea-Video`, nhấp đúp **SETUP.cmd**. Công cụ kiểm tra Python 3.11 x64, FFmpeg và FFprobe, thử dùng WinGet để cài thành phần còn thiếu rồi tạo .venv riêng. Cho phép trình cài Windows hoạt động khi được hỏi. Đợi dòng `OK - Da san sang`. Nếu cài thủ công, cần Python 3.11 x64 kèm Tcl/Tk và hai lệnh ffmpeg, ffprobe có trong PATH. Sau khi thay đổi PATH, mở lại cửa sổ rồi chạy SETUP.cmd lần nữa.
3. Mở đúng thư mục chứa AGENTS.md trong Codex, Claude Code hoặc Gemini CLI đã được cài và đăng nhập riêng. Gõ “Đọc ANALYSIS-STANDARD.md, phân tích video mẫu docs/cases/videos/v12_oiioii_juicer_remake.mp4 bằng tiếng Việt”. Mẫu có 8 đoạn và âm thanh. Nếu trợ lý không tự đọc tài liệu dự án, yêu cầu đọc AGENTS.md và ANALYSIS-STANDARD.md trước.
4. Dùng ID, đường dẫn hoặc link của bạn. Báo cáo nằm trong `out\gon`. Khi đã có .venv hợp lệ không cần chạy SETUP mỗi lần. Nếu thư mục di chuyển, chạy lại SETUP để kiểm tra đường dẫn. Môi trường cũ không tương thích được đổi tên thành .venv-backup-kèm-thời-gian.

**Phạm vi của gói.** Gói chương trình có mã xử lý, video mẫu, mẫu HTML và thư viện dạng wheel cho Python 3.11 x64 trên Windows. Python và FFmpeg chưa nằm trong ZIP. Khi máy đã có cả hai, phần cài thư viện dùng thư mục wheels311 mà không cần PyPI. Nếu dùng bản mã nguồn không có wheels311, SETUP tải thư viện qua Internet. Các mô hình nhận dạng, tải video mạng xã hội, AI trực tuyến và một số trình xử lý link vẫn có thể cần mạng, tài khoản hoặc công cụ bổ sung. Không có lịch sử trò chuyện hay khóa API trong gói. Chất lượng tùy khả năng đọc hình, nghe tiếng và làm theo chỉ dẫn của từng trợ lý.

**Tạo lại gói.** Tại thư mục gốc, chạy `.\.venv\Scripts\python.exe dong_goi.py` để tạo ZIP trong dist. Thêm `--data` nếu cần gói riêng chứa video ở Videos và downloads, các báo cáo gọn hoàn chỉnh và dữ liệu để xem lại. Chỉ chuyển gói riêng sang máy tin cậy. Các bản thử, tệp tạm, báo cáo chế độ đầy đủ và thư mục Git không đi kèm. Với video lớn hơn 32 MiB, chạy lại lệnh phân tích từ đường dẫn mới để cập nhật tham chiếu cục bộ. Khi sao chép thủ công hãy bỏ .venv và các tệp bí mật.

## Phân tích bằng ID TikTok

Gửi ID cho Codex hoặc dán từng ID vào **Phan-tich-link.cmd**, mỗi dòng một số. Ví dụ, `7682468982045314324` khớp với `norinpham_m4_7682468982045314324.mp4`. Hệ thống tìm trong Videos và downloads của dự án, Downloads và Downloads/downloads của người dùng, kể cả bản có hậu tố (1). Nếu có nhiều bản cùng ID, dùng bản sửa đổi gần nhất. Không truy cập mạng khi tra ID.

## Chỉ tải và lưu vào Videos

Mở **Tai-video.cmd** và dán link bài đăng công khai, mỗi dòng một link. Có thể kéo tệp .txt chứa link hoặc tệp video đã có vào nút chạy này. Công cụ dùng yt-dlp cho link bài đăng, kiểm tra luồng hình và tiếng bằng FFprobe và giải mã bằng FFmpeg trước khi lưu bản sao trong `Videos`. Tệp gốc được giữ nguyên. Không gọi AI. Nguồn thiếu hình, thiếu tiếng hoặc hoàn toàn im lặng sẽ báo lỗi và bị bỏ qua. Để phân tích, kéo video đã lưu vào **Phan-tich-gon.cmd**.

Với link TikTok đầy đủ dạng `https://www.tiktok.com/@ten/video/123`, công cụ ưu tiên tệp `ten_123.mp4` đã có trong `Videos`, `downloads` của dự án, `Downloads` của người dùng hoặc `Downloads/downloads`. Tên và ID phải khớp. Không tự gọi TikWM. Tùy chọn `--refresh` bỏ qua bước tìm tệp cục bộ và bộ nhớ đệm.

## Một link hoặc nhiều link

Nhấp đúp **Phan-tich-link.cmd**, dán link HTTP hoặc HTTPS vào ô nhập, mỗi dòng một link rồi chọn **Tải và phân tích**. Cũng có thể kéo tệp .txt UTF-8 chứa các link vào tệp .cmd. Dùng link video cụ thể mà bạn có quyền tải. Công cụ không lấy cookie trình duyệt, không tải toàn bộ kênh, danh sách phát hay luồng trực tiếp.

Một video mở báo cáo riêng. Nhiều video mở bảng so sánh trong `out/gon/Tong-hop-*.html`, gồm thời lượng, số cảnh, thời gian trung bình mỗi cảnh, chỉ số công khai nếu có và nhận xét về mở đầu sau khi phân tích. Nhấp tên video để xem từng cảnh. Link lỗi hiện trong bảng, các link sau vẫn chạy. Khi có lỗi, lệnh trả mã 1 dù các video còn lại đã xử lý thành công.

Chạy trong PowerShell nếu muốn truyền tham số. Thay URL minh họa bằng link thật và giữ dấu nháy, nhất là khi link có ký tự &.

```powershell
.\.venv\Scripts\python.exe .\phan_tich_gon.py --links --open 'https://example.org/a.mp4' 'https://example.org/b.mp4'
.\.venv\Scripts\python.exe .\phan_tich_gon.py --links --open '.\Videos\links.txt'
```

Mặc định chỉ chạy cục bộ sau khi tải. Muốn có nhận xét tiếng Việt, gửi một hoặc nhiều link cho Codex trong dự án này hoặc dùng tùy chọn API bên dưới. Không cần gửi link cho AI qua API, chương trình dùng cùng bảng ảnh và dữ liệu theo cảnh như với tệp trên máy.

Link giống hệt nhau chỉ tải một lần. Tệp và thông tin nguồn nằm ở `out/downloads`. Dùng `--refresh` để cập nhật khi nội dung hoặc chỉ số thay đổi. Nếu nội dung tệp giống nhau, chương trình dùng lại kết quả theo mã video. Số liệu không được nền tảng cung cấp sẽ để trống. Khả năng tải phụ thuộc quyền xem và hỗ trợ của yt-dlp. Có thể cập nhật bằng `.\.venv\Scripts\python.exe -m pip install -U "yt-dlp[default]"`. Chạy `.\.venv\Scripts\python.exe kiem_tra_link.py` để kiểm thử qua HTTP trên máy.

## Chế độ gọn cho video nhiều cảnh

Kéo video vào **Phan-tich-gon.cmd** hoặc mở tệp rồi chọn video. Chế độ mặc định xử lý trên máy, tách cảnh, lưu âm thanh mono 16 kHz nếu có, chọn ảnh đầu, giữa, cuối và bổ sung theo chuyển động. Mở báo cáo tiếng Việt từ thư mục `out/gon/<mã video>`. Một bản xem trước chưa có nhận xét sẽ ghi rõ số cảnh đã phân tích. Video MP4 tối đa 32 MiB được nhúng, các video khác cần giữ tệp gốc và codec trình duyệt hỗ trợ.

**Dùng trong Codex** — Gửi video hoặc đường dẫn và yêu cầu “Phân tích gọn bằng tiếng Việt”. Codex đọc bảng ảnh và nghe âm thanh, ghi nhận xét JSON rồi chạy lại cùng lệnh để cập nhật HTML. Không cần khóa API riêng cho cách này.

**Chạy tự động với API riêng** — Cấu hình biến môi trường `REA_VLM_BASE_URL`, `REA_VLM_MODEL`, `REA_VLM_API_KEY` cho dịch vụ tương thích của repo hoặc `GEMINI_API_KEY`. Chỉ bật khi đồng ý gửi các ảnh và văn bản liên quan, gồm lời nhận dạng nếu có. Nhà cung cấp có thể tính phí.

```powershell
.\.venv\Scripts\python.exe .\phan_tich_gon.py --ai --asr --open ".\Videos\clip.mp4"
```

- Bỏ `--asr` để không nhận dạng lời. Khi bật, mô hình chạy cục bộ và lần đầu có thể phải tải về. Mô hình mặc định hạn chế với tiếng Việt. AI qua API chỉ nhận ảnh và văn bản, không trực tiếp nghe nhạc hoặc hiệu ứng. Để đánh giá tiếng động, nghe `audio.wav` cùng video.
- Bỏ `--ai` để không gọi dịch vụ. Chạy lại cùng video và cùng tùy chọn âm thanh để tiếp tục. Mỗi nhóm tối đa 10 cảnh. Cảnh cần xem kỹ có thêm 5 ảnh trong một lượt kiểm tra. Các câu trả lời chưa chắc chắn được đánh dấu trong báo cáo.
- Tệp `batch-0001.txt` chỉ dẫn đầu vào và định dạng cho `batch-0001.json`. Lưu JSON UTF-8 rồi chạy lại để lấy yêu cầu kế tiếp, kể cả `review-*.txt` và tổng hợp `outline-*.txt`, `summary.txt`. Khi sửa một kết quả cũ, chuyển các JSON của nhóm sau và các bản tổng hợp sang thư mục khác trước khi chạy lại để cập nhật ngữ cảnh. Muốn làm mới toàn bộ, đổi tên thư mục kết quả cũ.
- `timeline.json` lưu mốc cắt. `report.json` chứa dữ liệu đã ghép. Không sửa HTML vì chương trình tạo lại từ `mau_vi.html`. Chạy kiểm thử bằng `.\.venv\Scripts\python.exe kiem_tra_gon.py`.

## Chế độ đầy đủ của repo

Kéo video vào **Phan-tich.cmd** hoặc nhấp đúp tệp này để chọn một hay nhiều video. Có thể chọn tệp ở bất cứ thư mục nào. Thư mục `Videos` chỉ là nơi chọn mặc định.

Mỗi lần chạy tạo thư mục mới trong `out`. Khi hoàn tất, trình duyệt mở `report.html`. Xem `storyboard.jpg` để đối chiếu các cảnh và `VIDEO.md` để tra cứu dữ liệu. Giữ các tệp cùng thư mục để xem được hình minh họa.

Báo cáo tự động dùng tiếng Anh. Để phân tích sâu, gửi đường dẫn video cho Codex trong dự án này và yêu cầu “Phân tích từng cảnh bằng rea-video, kiểm tra khung hình và tóm tắt bằng tiếng Việt”. Phân loại cảnh quay thật hay AI cần được kiểm tra bằng hình ảnh.

Tệp chạy tắt dịch vụ AI bên ngoài. Lần đầu xử lý âm thanh có thể cần Internet để tải mô hình. Nhận dạng lời thoại mặc định chưa hỗ trợ tốt tiếng Việt.

Để chạy nhanh, mở PowerShell tại thư mục dự án và thay đường dẫn video trong lệnh sau. Chế độ này bỏ nhận dạng chữ, lời thoại, phân biệt người nói và tách âm thanh. Mở báo cáo theo đường dẫn in ra.

```powershell
.\.venv\Scripts\python.exe .\phan_tich.py --quick ".\Videos\clip.mp4"
```
