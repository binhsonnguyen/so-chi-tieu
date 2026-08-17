"""Kiểm thử module ``sochitieu.luu_tru`` (đọc/ghi file JSON và xuất CSV)."""

import json

from sochitieu import luu_tru


def _giao_dich_mau():
    """Trả về một list nhỏ gồm 3 giao dịch dùng chung cho các test."""
    return [
        {"ma": "GD0001", "ngay": "2026-06-01", "danh_muc": "an_uong",
         "mo_ta": "Cơm trưa", "so_tien": 45000, "loai": "chi"},
        {"ma": "GD0002", "ngay": "2026-06-02", "danh_muc": "luong",
         "mo_ta": "Lương tháng 5", "so_tien": 9500000, "loai": "thu"},
        {"ma": "GD0003", "ngay": "2026-06-03", "danh_muc": "di_chuyen",
         "mo_ta": "Xăng xe", "so_tien": 90000, "loai": "chi"},
    ]


# ------------------------- doc_du_lieu -------------------------

def test_doc_file_khong_ton_tai(tmp_path):
    """File chưa tồn tại: trả về cấu trúc rỗng hợp lệ, không sinh lỗi."""
    du_lieu = luu_tru.doc_du_lieu(str(tmp_path / "chua_co.json"))
    assert du_lieu["giao_dich"] == []
    assert "phien_ban" in du_lieu


def test_doc_file_json_hong(tmp_path):
    """File JSON hỏng: trả về cấu trúc rỗng thay vì làm sập ứng dụng."""
    tep = tmp_path / "hong.json"
    tep.write_text("{ đây không phải JSON", encoding="utf-8")
    assert luu_tru.doc_du_lieu(str(tep))["giao_dich"] == []


def test_doc_file_rong(tmp_path):
    """File rỗng cũng được xử lý an toàn."""
    tep = tmp_path / "rong.json"
    tep.write_text("", encoding="utf-8")
    assert luu_tru.doc_du_lieu(str(tep))["giao_dich"] == []


def test_doc_file_sai_cau_truc(tmp_path):
    """JSON hợp lệ nhưng không đúng cấu trúc mong đợi vẫn cho kết quả rỗng."""
    tep = tmp_path / "sai.json"
    tep.write_text('["a", "b"]', encoding="utf-8")
    assert luu_tru.doc_du_lieu(str(tep))["giao_dich"] == []


# ------------------------- ghi_du_lieu -------------------------

def test_ghi_roi_doc_lai_dung(tmp_path):
    """Ghi rồi đọc lại phải ra đúng dữ liệu ban đầu (round-trip)."""
    tep = str(tmp_path / "chi_tieu.json")
    goc = {"phien_ban": "1.0", "giao_dich": _giao_dich_mau()}
    assert luu_tru.ghi_du_lieu(tep, goc) is True

    doc_lai = luu_tru.doc_du_lieu(tep)
    assert len(doc_lai["giao_dich"]) == 3
    assert doc_lai["giao_dich"][0]["mo_ta"] == "Cơm trưa"
    assert doc_lai["giao_dich"][1]["so_tien"] == 9500000


def test_ghi_du_lieu_tao_thu_muc_va_khong_de_lai_file_tam(tmp_path):
    """Hàm ghi tự tạo thư mục con và dọn sạch file tạm ``.tmp``."""
    tep = str(tmp_path / "sau" / "hon" / "chi_tieu.json")
    assert luu_tru.ghi_du_lieu(tep, luu_tru.cau_truc_rong()) is True
    assert not (tmp_path / "sau" / "hon" / "chi_tieu.json.tmp").exists()


def test_ghi_du_lieu_giu_tieng_viet_co_dau(tmp_path):
    """Dữ liệu ghi ra phải là tiếng Việt có dấu (không bị escape \\uXXXX)."""
    tep = tmp_path / "tv.json"
    luu_tru.ghi_du_lieu(str(tep), {"phien_ban": "1.0",
                                   "giao_dich": _giao_dich_mau()})
    noi_dung = tep.read_text(encoding="utf-8")
    assert "Cơm trưa" in noi_dung
    # Bảo đảm file đúng JSON
    assert json.loads(noi_dung)["phien_ban"] == "1.0"


# ------------------------- sinh_ma_moi -------------------------

def test_sinh_ma_tren_danh_sach_rong():
    """Danh sách rỗng thì mã đầu tiên là GD0001."""
    assert luu_tru.sinh_ma_moi([]) == "GD0001"


def test_sinh_ma_tang_dan():
    """Mã mới luôn lớn hơn mã lớn nhất hiện có."""
    assert luu_tru.sinh_ma_moi(_giao_dich_mau()) == "GD0004"


def test_sinh_ma_bo_qua_ma_khong_dung_dinh_dang():
    """Các mã lạ bị bỏ qua khi tính mã tiếp theo."""
    danh_sach = [{"ma": "XYZ"}, {"ma": "GD0012"}, {"ma": ""}]
    assert luu_tru.sinh_ma_moi(danh_sach) == "GD0013"


# ------------------------- them / xoa / tim -------------------------

def test_them_giao_dich_tu_sinh_ma():
    """Giao dịch thêm vào được gắn mã tự động."""
    du_lieu = {"phien_ban": "1.0", "giao_dich": _giao_dich_mau()}
    moi = luu_tru.them_giao_dich(du_lieu, {
        "ma": "", "ngay": "2026-06-05", "danh_muc": "khac",
        "mo_ta": "Nạp điện thoại", "so_tien": 100000, "loai": "chi"})
    assert moi["ma"] == "GD0004"
    assert len(du_lieu["giao_dich"]) == 4


def test_xoa_giao_dich_ton_tai():
    """Xoá mã có thật trả về True và danh sách giảm một phần tử."""
    du_lieu = {"phien_ban": "1.0", "giao_dich": _giao_dich_mau()}
    assert luu_tru.xoa_giao_dich(du_lieu, "GD0002") is True
    assert len(du_lieu["giao_dich"]) == 2
    assert luu_tru.tim_giao_dich(du_lieu["giao_dich"], "GD0002") is None


def test_xoa_ma_khong_ton_tai():
    """Xoá mã không có thật trả về False và không làm mất dữ liệu."""
    du_lieu = {"phien_ban": "1.0", "giao_dich": _giao_dich_mau()}
    assert luu_tru.xoa_giao_dich(du_lieu, "GD9999") is False
    assert len(du_lieu["giao_dich"]) == 3


# ------------------------- xuat_csv -------------------------

def test_xuat_csv_dung_so_dong(tmp_path):
    """File CSV có 1 dòng tiêu đề + đúng số dòng giao dịch."""
    tep = tmp_path / "bao_cao.csv"
    so_dong = luu_tru.xuat_csv(str(tep), _giao_dich_mau())
    assert so_dong == 3

    noi_dung = tep.read_text(encoding="utf-8-sig")
    cac_dong = [dong for dong in noi_dung.splitlines() if dong.strip() != ""]
    assert len(cac_dong) == 4
    assert cac_dong[0].startswith("Mã,Ngày")


def test_xuat_csv_co_bom_utf8(tmp_path):
    """File CSV bắt đầu bằng BOM để Excel đọc đúng tiếng Việt."""
    tep = tmp_path / "bao_cao.csv"
    luu_tru.xuat_csv(str(tep), _giao_dich_mau())
    byte_dau = tep.read_bytes()[:3]
    assert byte_dau == b"\xef\xbb\xbf"


def test_noi_dung_csv_doi_ma_thanh_ten_tieng_viet():
    """Cột danh mục và loại được ghi bằng tên tiếng Việt, không phải mã."""
    noi_dung = luu_tru.noi_dung_csv(_giao_dich_mau())
    assert "Ăn uống" in noi_dung
    assert "Chi tiêu" in noi_dung
    assert "an_uong" not in noi_dung
