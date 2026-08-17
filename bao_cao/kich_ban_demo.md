# Kịch bản quay clip demo — Ứng dụng "Sổ Chi Tiêu"

**Bài tập lớn môn Khoa học Dữ liệu — Trường Đại học Thành Đô**
Sinh viên thực hiện: Nguyễn Bình Sơn
Thời lượng dự kiến: **3 phút 30 giây** (khoảng 3–4 phút)

Clip bám đúng 4 tiêu chí nghiệm thu của đề bài:

1. Khởi động chương trình và giao diện hoạt động được.
2. Thực hiện trọn một luồng nghiệp vụ: **thêm → xem → lọc → thống kê**.
3. Dữ liệu được lưu ra file (mở trực tiếp file JSON để chứng minh).
4. Tắt chương trình rồi mở lại, dữ liệu cũ được đọc lại đúng.

---

## Chuẩn bị trước khi quay

| Việc cần làm | Ghi chú |
| --- | --- |
| Mở sẵn 3 cửa sổ và sắp xếp gọn trên màn hình | (1) Terminal, (2) Google Chrome, (3) trình soạn thảo hoặc Finder đang mở thư mục `du_lieu/` |
| Đặt độ phân giải màn hình và cỡ chữ Terminal đủ lớn | Cỡ chữ Terminal 16–18pt để người xem clip đọc được lệnh |
| Kiểm tra môi trường ảo đã cài đủ thư viện | `source .venv/bin/activate` rồi `pip install -r requirements.txt` |
| Chạy thử `pytest -q` một lần cho chắc | Phải thấy `71 passed` |
| Đảm bảo file `du_lieu/chi_tieu.json` đang có **45 giao dịch** gốc | Sao lưu trước: `cp du_lieu/chi_tieu.json du_lieu/chi_tieu.json.bak` |
| Đóng hết tab Chrome không liên quan, tắt thông báo hệ thống | Bật chế độ "Do Not Disturb" của macOS |
| Xoá lịch sử gợi ý ở thanh địa chỉ Chrome (không bắt buộc) | Tránh hiện các đường dẫn lạ khi gõ URL |
| Tắt server nếu đang chạy sẵn | `pkill -f app.py` — clip phải bắt đầu từ trạng thái chưa chạy |
| Viết sẵn ra giấy nội dung giao dịch sẽ thêm | Ngày hôm nay · Chi tiêu · Ăn uống · "Cơm trưa họp nhóm bài tập lớn" · 65000 |

---

## Bảng kịch bản

| Thời lượng | Thao tác trên máy | Lời thuyết minh |
| --- | --- | --- |
| **00:00 – 00:20** (20s) | Hiện màn hình Terminal đang ở thư mục dự án. Gõ `ls` để thấy `app.py`, `sochitieu/`, `templates/`, `du_lieu/`, `tests/`. | "Xin chào cô/thầy và các bạn. Em là Nguyễn Bình Sơn, xin trình bày bài tập lớn môn Khoa học Dữ liệu: ứng dụng web *Sổ Chi Tiêu*, giúp quản lý và phân tích chi tiêu cá nhân. Đây là cấu trúc dự án: điểm chạy `app.py`, gói xử lý nghiệp vụ `sochitieu`, giao diện `templates`, dữ liệu `du_lieu` và bộ kiểm thử `tests`." |
| **00:20 – 00:40** (20s) | Gõ `source .venv/bin/activate`, rồi `pytest -q`. Chờ hiện `71 passed`. | "Trước khi chạy, em kiểm chứng chất lượng bằng bộ kiểm thử tự động. Toàn bộ 71 trường hợp kiểm thử đều đạt, bao gồm kiểm tra dữ liệu nhập, đọc/ghi file JSON, lọc, thống kê và các đường dẫn web." |
| **00:40 – 01:00** (20s) | **Tiêu chí 1.** Gõ `python app.py`. Đọc rõ dòng thông báo `Sổ Chi Tiêu đang chạy tại http://127.0.0.1:5057`. Chuyển sang Chrome, gõ địa chỉ đó, nhấn Enter. Trang danh sách hiện ra. | "Em khởi động chương trình bằng lệnh `python app.py`. Chương trình chạy máy chủ web nội bộ ở cổng 5057. Em mở trình duyệt tại địa chỉ này — giao diện hiện lên đầy đủ: dải thẻ tóm tắt tổng thu, tổng chi, số dư, và bảng 45 giao dịch được sắp xếp theo ngày giảm dần." |
| **01:00 – 01:15** (15s) | Cuộn chậm trang chủ từ trên xuống dưới rồi cuộn lại lên đầu. Trỏ chuột lần lượt vào 4 thẻ tóm tắt. | "Toàn bộ dữ liệu mẫu gồm 45 giao dịch trong ba tháng, từ tháng 5 đến tháng 7 năm 2026. Tổng thu 32.150.000 đồng, tổng chi 16.247.000 đồng, số dư còn 15.903.000 đồng. Mỗi giao dịch đều có mã, ngày, danh mục kèm biểu tượng, mô tả, loại thu hay chi, và số tiền." |
| **01:15 – 01:50** (35s) | **Tiêu chí 2 — bước THÊM.** Bấm nút "Thêm mới". Điền lần lượt: ngày hôm nay, Loại "Chi tiêu", Danh mục "Ăn uống", Mô tả "Cơm trưa họp nhóm bài tập lớn", Số tiền `65000`. Bấm "Lưu giao dịch". | "Bây giờ em thực hiện một luồng nghiệp vụ hoàn chỉnh. Đầu tiên là thêm giao dịch mới. Form có sẵn ngày mặc định là hôm nay. Em chọn loại Chi tiêu, danh mục Ăn uống, nhập mô tả và số tiền 65.000 đồng, rồi bấm Lưu giao dịch." |
| **01:50 – 02:05** (15s) | Trang chủ hiện lại. Trỏ chuột vào thông báo xanh, rồi vào dòng đầu bảng (mã GD0046) và vào thẻ "Giao dịch đang xem" (46/46). | "Chương trình báo thành công bằng thông báo màu xanh, ghi rõ mã giao dịch vừa tạo là GD0046. Giao dịch mới nằm ngay dòng đầu bảng, và số lượng giao dịch đã tăng từ 45 lên 46. Tổng chi cũng được cập nhật tự động." |
| **02:05 – 02:20** (15s) | **Bước kiểm tra lỗi nhập liệu.** Bấm "Thêm mới", nhập Mô tả "Thử nhập sai", Số tiền gõ chữ `abc`, bấm "Lưu giao dịch". Trỏ vào thông báo đỏ. Bấm "Huỷ bỏ" để quay về. | "Chương trình cũng kiểm tra dữ liệu nhập. Nếu em cố tình nhập số tiền là chữ, chương trình hiện thông báo lỗi màu đỏ, giữ lại những gì em đã nhập và không ghi gì vào file dữ liệu." |
| **02:20 – 02:45** (25s) | **Bước LỌC & TÌM KIẾM.** Ở trang chủ, chọn Danh mục "Ăn uống" rồi bấm "Lọc" — bảng còn 10 dòng. Tiếp tục chọn Tháng "Th7/2026" rồi bấm "Lọc". Bấm "Xoá lọc". Gõ `com` vào ô tìm kiếm rồi bấm "Lọc". | "Tiếp theo là chức năng xem và lọc. Em lọc theo danh mục Ăn uống — bảng chỉ còn các giao dịch ăn uống, các thẻ tóm tắt tính lại theo đúng kết quả lọc. Em lọc thêm theo tháng 7. Và đây là ô tìm kiếm theo mô tả: em gõ `com` không dấu, chương trình vẫn tìm ra các dòng 'Cơm trưa' có dấu — nhờ hàm bỏ dấu tiếng Việt tự viết trong mã nguồn." |
| **02:45 – 03:05** (20s) | **Bước THỐNG KÊ.** Bấm "Xoá lọc", rồi bấm "Thống kê" trên thanh menu. Cuộn chậm qua bảng số liệu, biểu đồ cột ngang theo danh mục, rồi biểu đồ cột dọc theo tháng. | "Cuối luồng là trang thống kê — phần phân tích dữ liệu của bài. Chương trình tính tổng thu, tổng chi, số dư, chi trung bình mỗi giao dịch, giao dịch chi lớn nhất và nhỏ nhất. Bảng chi theo danh mục kèm tỉ lệ phần trăm cho thấy Nhà ở chiếm hơn 56% chi tiêu. Hai biểu đồ này được sinh trực tiếp bằng SVG từ dữ liệu, không dùng thư viện ngoài: biểu đồ cột ngang theo danh mục và biểu đồ cột dọc so sánh ba tháng." |
| **03:05 – 03:20** (15s) | **Tiêu chí 3.** Chuyển sang cửa sổ soạn thảo/Finder, mở file `du_lieu/chi_tieu.json`. Nhấn `Cmd+F` tìm "Cơm trưa họp nhóm" để con trỏ nhảy tới bản ghi GD0046. | "Vậy dữ liệu được lưu ở đâu? Đây là file `du_lieu/chi_tieu.json`. Em tìm mô tả của giao dịch vừa thêm — bản ghi GD0046 đã nằm sẵn trong file, đúng ngày, đúng danh mục, đúng số tiền. Nghĩa là chương trình đã ghi dữ liệu xuống file thật, chứ không chỉ giữ trong bộ nhớ." |
| **03:20 – 03:40** (20s) | **Tiêu chí 4.** Quay lại Terminal, nhấn `Ctrl+C` để tắt server. Chuyển sang Chrome, tải lại trang — hiện lỗi không kết nối được. Quay lại Terminal, gõ lại `python app.py`. Tải lại trang Chrome. | "Cuối cùng, em kiểm tra tính bền vững của dữ liệu. Em nhấn Ctrl+C để tắt chương trình. Tải lại trang thì trình duyệt báo không kết nối được — đúng như mong đợi vì máy chủ đã tắt. Giờ em khởi động lại chương trình bằng đúng lệnh ban đầu và tải lại trang." |
| **03:40 – 03:55** (15s) | Trang chủ hiện lại. Trỏ vào thẻ "Giao dịch đang xem" (46/46) và vào dòng GD0046 ở đầu bảng. Bấm "Xuất CSV", mở file vừa tải bằng Excel/Numbers cho thấy dữ liệu tiếng Việt đúng dấu. | "Dữ liệu cũ được đọc lại đầy đủ: vẫn 46 giao dịch, giao dịch GD0046 em thêm trước khi tắt máy vẫn còn nguyên. Ngoài ra chương trình còn cho phép xuất toàn bộ dữ liệu ra file CSV mở được bằng Excel với tiếng Việt hiển thị đúng dấu." |
| **03:55 – 04:00** (5s) | Về trang chủ, giữ màn hình tĩnh vài giây rồi kết thúc. | "Trên đây là toàn bộ phần trình bày ứng dụng Sổ Chi Tiêu. Em xin cảm ơn cô/thầy và các bạn đã theo dõi." |

---

## Sau khi quay xong

Nếu muốn hoàn nguyên dữ liệu về đúng 45 giao dịch gốc (để bàn giao mã nguồn sạch):

```bash
# xoá giao dịch demo ngay trên giao diện bằng nút "Xoá" ở dòng GD0046
# hoặc khôi phục từ bản sao lưu:
cp du_lieu/chi_tieu.json.bak du_lieu/chi_tieu.json
```

Kiểm tra lại số giao dịch:

```bash
python -c "import json; print(len(json.load(open('du_lieu/chi_tieu.json'))['giao_dich']))"
# kết quả mong đợi: 45
```

---

## Gợi ý công cụ quay màn hình trên macOS (Shift + Cmd + 5)

1. Nhấn **Shift + Cmd + 5** để mở thanh công cụ chụp/quay màn hình có sẵn của macOS (không cần cài thêm phần mềm).
2. Chọn biểu tượng **"Record Entire Screen"** (quay toàn màn hình) hoặc **"Record Selected Portion"** (quay một vùng) — nên quay toàn màn hình để người xem thấy được cả Terminal và trình duyệt.
3. Mở menu **Options** và thiết lập:
   - **Microphone**: chọn micro đang dùng (bắt buộc, để thu lời thuyết minh trực tiếp).
   - **Save to**: chọn Desktop hoặc một thư mục dễ tìm.
   - **Show Mouse Clicks**: **bật** — mỗi lần bấm chuột sẽ có vòng tròn đen, giúp người xem theo dõi thao tác.
   - **Timer**: đặt 5 giây để có thời gian chuẩn bị trước khi bắt đầu nói.
4. Bấm **Record** để bắt đầu. Nói chậm, rõ, đúng theo cột "Lời thuyết minh".
5. Kết thúc: bấm biểu tượng **hình vuông (Stop)** trên thanh menu ở góc trên bên phải màn hình, hoặc nhấn **Cmd + Ctrl + Esc**.
6. File `.mov` được lưu tự động. Nếu cần cắt bỏ đoạn đầu/cuối, mở file bằng **QuickTime Player** → menu **Edit** → **Trim** (hoặc `Cmd + T`), kéo hai đầu thanh vàng rồi bấm **Trim**.
7. Nếu file quá lớn, mở bằng QuickTime Player → **File** → **Export As** → chọn **1080p** để giảm dung lượng trước khi nộp.

**Lưu ý khi thu âm:** quay trong phòng yên tĩnh, giữ khoảng cách micro ổn định. Nếu nói bị sai, cứ dừng vài giây rồi nói lại câu đó — sau này cắt bằng QuickTime, không cần quay lại từ đầu.
