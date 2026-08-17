# Sổ Chi Tiêu — Ứng dụng web quản lý & phân tích chi tiêu cá nhân

Bài tập lớn môn **Khoa học Dữ liệu** — Trường Đại học Thành Đô.
Sinh viên thực hiện: **Nguyễn Bình Sơn**.

## 1. Giới thiệu

"Sổ Chi Tiêu" là một ứng dụng web nhỏ viết bằng **Python + Flask**, giúp người
dùng ghi lại các khoản thu — chi hằng ngày và tự động phân tích thói quen chi
tiêu của mình.

Toàn bộ phần thống kê và biểu đồ đều được **viết bằng Python thuần** (list,
dictionary, vòng lặp, xử lý chuỗi) — **không dùng pandas, numpy hay bất kỳ thư
viện vẽ biểu đồ nào** — nhằm thể hiện rõ các kiến thức Python nền tảng:

| Kiến thức | Thể hiện ở đâu |
|---|---|
| Hàm & docstring | mọi module trong `sochitieu/` |
| Điều kiện, vòng lặp | `thong_ke.py`, `bieu_do.py` |
| List & dictionary | `DANH_MUC`, danh sách giao dịch, các hàm gom nhóm |
| Xử lý chuỗi | `bo_dau`, `lam_sach_chuoi`, sinh mã `GD0001`, ghép chuỗi SVG |
| Đọc / ghi file | `luu_tru.py` (JSON, CSV) |
| `try/except` | `kiem_tra.py` (`LoiDuLieu`), `luu_tru.py` (lỗi file) |
| Kiểm thử | `tests/` với 71 test case pytest |

## 2. Các chức năng chính (mô tả để chụp ảnh minh hoạ)

1. **Trang danh sách (`/`)** — bảng giao dịch gồm Mã / Ngày / Danh mục / Mô tả /
   Loại / Số tiền, kèm nút xoá từng dòng. Phía trên là dải **4 thẻ tóm tắt**
   (tổng thu, tổng chi, số dư, số giao dịch đang xem) và **khung lọc** gồm:
   chọn danh mục, chọn tháng, ô tìm kiếm theo mô tả.
2. **Tìm kiếm không dấu** — gõ `com trua` vẫn tìm ra "Cơm trưa văn phòng",
   nhờ hàm `bo_dau` dùng module `unicodedata`.
3. **Trang thêm mới (`/them`)** — form 5 ô nhập. Nhập sai (số tiền là chữ, ngày
   ở tương lai, mô tả rỗng…) sẽ hiện **khung thông báo đỏ** và giữ lại dữ liệu
   đã nhập; nhập đúng thì hiện **thông báo xanh** và quay về trang danh sách.
4. **Trang thống kê (`/thong-ke`)** — tổng thu / tổng chi / số dư / trung bình
   mỗi giao dịch chi, giao dịch chi lớn nhất & nhỏ nhất, bảng chi theo danh mục
   (số tiền, tỉ lệ %, số giao dịch), bảng chi theo tháng, và **2 biểu đồ SVG**:
   cột ngang theo danh mục, cột dọc theo tháng.
5. **Xuất CSV (`/xuat-csv`)** — tải file `so_chi_tieu_<ngày>.csv`, có BOM
   `utf-8-sig` nên Microsoft Excel mở lên hiển thị đúng tiếng Việt.
6. **Trang lỗi 404** — địa chỉ không tồn tại sẽ ra trang thông báo tiếng Việt
   thay vì trang lỗi mặc định của Flask.

## 3. Cài đặt

```bash
# 1. Tạo môi trường ảo
python -m venv .venv

# 2. Kích hoạt môi trường ảo
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows

# 3. Cài các thư viện cần thiết
pip install -r requirements.txt
```

## 4. Chạy ứng dụng

```bash
python app.py
```

Sau đó mở trình duyệt tại địa chỉ: **http://127.0.0.1:5057**

## 5. Cấu trúc thư mục

```
so-chi-tieu/
├── app.py                     # Điểm chạy: Flask app + các route
├── conftest.py                # Cấu hình đường dẫn cho pytest
├── requirements.txt           # Danh sách thư viện
├── README.md                  # Tài liệu hướng dẫn (file này)
├── .gitignore
├── sochitieu/                 # Gói lõi của ứng dụng
│   ├── __init__.py
│   ├── danh_muc.py            # Dictionary cấu hình 10 danh mục thu/chi
│   ├── kiem_tra.py            # Kiểm tra dữ liệu nhập, lớp lỗi LoiDuLieu
│   ├── luu_tru.py             # Đọc/ghi JSON an toàn, xuất CSV, sinh mã
│   ├── thong_ke.py            # Thống kê bằng Python thuần
│   └── bieu_do.py             # Sinh biểu đồ SVG bằng ghép chuỗi
├── templates/                 # Giao diện Jinja2
│   ├── base.html              # Khung chung: header, menu, flash, footer
│   ├── danh_sach.html
│   ├── them_moi.html
│   ├── thong_ke.html
│   └── loi_404.html
├── static/
│   └── style.css              # CSS thuần, màu chủ đạo xanh mực #1e4a7a
├── du_lieu/
│   └── chi_tieu.json          # Dữ liệu mẫu: 45 giao dịch, 3 tháng
└── tests/
    ├── test_kiem_tra.py       # 28 test kiểm tra dữ liệu nhập
    ├── test_luu_tru.py        # 16 test đọc/ghi file, sinh mã, CSV
    └── test_thong_ke.py       # 27 test thống kê, lọc, biểu đồ
```

## 6. Mô hình dữ liệu

File `du_lieu/chi_tieu.json`:

```json
{
  "phien_ban": "1.0",
  "giao_dich": [
    {
      "ma": "GD0001",
      "ngay": "2026-05-05",
      "danh_muc": "luong",
      "mo_ta": "Lương tháng 4 công ty",
      "so_tien": 9500000,
      "loai": "thu"
    }
  ]
}
```

- `loai` chỉ nhận `"thu"` hoặc `"chi"`; `so_tien` là số nguyên dương (đồng).
- 8 danh mục chi: Ăn uống, Di chuyển, Nhà ở, Học tập, Giải trí, Sức khoẻ,
  Mua sắm, Khác. 2 danh mục thu: Lương, Thu khác.

## 7. Chạy kiểm thử

```bash
pytest -q          # chạy toàn bộ 71 test
pytest -v          # xem tên từng test
pytest tests/test_thong_ke.py   # chỉ chạy một file test
```

Kết quả mong đợi: `71 passed`.

## 8. Số liệu của dữ liệu mẫu (dùng cho báo cáo)

| Chỉ số | Giá trị |
|---|---|
| Số giao dịch | 45 (15 giao dịch mỗi tháng) |
| Tổng thu | 32.150.000 ₫ |
| Tổng chi | 16.247.000 ₫ |
| Số dư | 15.903.000 ₫ |
| Trung bình mỗi giao dịch chi | 416.590 ₫ |
| Danh mục chi nhiều nhất | Nhà ở — 9.110.000 ₫ (56,1%) |
| Chi tháng 5/2026 | 4.485.000 ₫ |
| Chi tháng 6/2026 | 5.872.000 ₫ |
| Chi tháng 7/2026 | 5.890.000 ₫ |

## 9. Quyển báo cáo và minh chứng

| Nội dung | Đường dẫn |
|---|---|
| Quyển báo cáo (HTML, in khổ A4) | `bao_cao/index.html` |
| CSS trình bày bản in | `bao_cao/bao_cao.css` |
| Ảnh minh chứng chạy chương trình | `bao_cao/minh_chung/` (14 hình) |
| Kịch bản quay clip demo | `bao_cao/kich_ban_demo.md` |

Cách xuất PDF để đóng quyển: mở `bao_cao/index.html` bằng Chrome → nhấn nút
**In / Lưu PDF** ở đầu trang (hoặc `Cmd/Ctrl + P`) → chọn khổ **A4**, lề
**Mặc định**, bật **Đồ hoạ nền**.

## 10. Thông tin môn học

- **Môn học:** Khoa học Dữ liệu
- **Trường:** Đại học Thành Đô
- **Sinh viên:** Nguyễn Bình Sơn
- **Ngôn ngữ / công cụ:** Python 3.14, Flask 3.1.3, pytest
