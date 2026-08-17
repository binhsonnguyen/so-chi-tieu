"""Kiểm thử module ``sochitieu.thong_ke`` và ``sochitieu.bieu_do``."""

import os

import pytest

from sochitieu import bieu_do, luu_tru, thong_ke

# Đường dẫn tới file dữ liệu mẫu của ứng dụng
THU_MUC_GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUONG_DAN_MAU = os.path.join(THU_MUC_GOC, "du_lieu", "chi_tieu.json")


@pytest.fixture
def du_lieu_mau():
    """Fixture: đọc 45 giao dịch mẫu từ file dữ liệu của ứng dụng."""
    return luu_tru.doc_du_lieu(DUONG_DAN_MAU)["giao_dich"]


def _ba_giao_dich():
    """List nhỏ dùng để kiểm tra các phép tính cơ bản."""
    return [
        {"ma": "GD0001", "ngay": "2026-05-10", "danh_muc": "an_uong",
         "mo_ta": "Cơm trưa văn phòng", "so_tien": 50000, "loai": "chi"},
        {"ma": "GD0002", "ngay": "2026-06-10", "danh_muc": "an_uong",
         "mo_ta": "Trà sữa với bạn", "so_tien": 30000, "loai": "chi"},
        {"ma": "GD0003", "ngay": "2026-06-11", "danh_muc": "luong",
         "mo_ta": "Lương tháng 5", "so_tien": 1000000, "loai": "thu"},
    ]


# ------------------------- định dạng và bỏ dấu -------------------------

def test_dinh_dang_tien():
    """Số tiền được ngăn cách hàng nghìn bằng dấu chấm và có ký hiệu đồng."""
    assert thong_ke.dinh_dang_tien(45000) == "45.000 ₫"
    assert thong_ke.dinh_dang_tien(1234567) == "1.234.567 ₫"
    assert thong_ke.dinh_dang_tien(0) == "0 ₫"


def test_dinh_dang_tien_gia_tri_khong_phai_so():
    """Giá trị không phải số cũng không làm sập giao diện."""
    assert thong_ke.dinh_dang_tien("abc") == "0 ₫"


def test_bo_dau():
    """Hàm bỏ dấu chuyển tiếng Việt có dấu thành chữ thường không dấu."""
    assert thong_ke.bo_dau("Cơm trưa Đại học") == "com trua dai hoc"
    assert thong_ke.bo_dau("Xăng xe máy") == "xang xe may"


# ------------------------- các phép tính cơ bản -------------------------

def test_tong_theo_loai():
    """Tổng thu và tổng chi được tính đúng."""
    danh_sach = _ba_giao_dich()
    assert thong_ke.tong_theo_loai(danh_sach, "chi") == 80000
    assert thong_ke.tong_theo_loai(danh_sach, "thu") == 1000000


def test_tinh_so_du():
    """Số dư bằng tổng thu trừ tổng chi."""
    assert thong_ke.tinh_so_du(_ba_giao_dich()) == 920000


def test_trung_binh_chi():
    """Trung bình chi = 80000 / 2 giao dịch chi = 40000."""
    assert thong_ke.trung_binh_chi(_ba_giao_dich()) == 40000


def test_thong_ke_tren_danh_sach_rong():
    """Danh sách rỗng: mọi hàm trả về 0/None, không có ZeroDivisionError."""
    assert thong_ke.tong_theo_loai([], "chi") == 0
    assert thong_ke.tinh_so_du([]) == 0
    assert thong_ke.trung_binh_chi([]) == 0
    assert thong_ke.giao_dich_lon_nhat([]) is None
    assert thong_ke.giao_dich_nho_nhat([]) is None
    assert thong_ke.chi_theo_danh_muc([]) == []
    assert thong_ke.chi_theo_thang([]) == []
    assert thong_ke.tom_tat([])["so_giao_dich"] == 0


def test_giao_dich_lon_nhat_va_nho_nhat():
    """Tìm đúng giao dịch chi lớn nhất và nhỏ nhất."""
    danh_sach = _ba_giao_dich()
    assert thong_ke.giao_dich_lon_nhat(danh_sach)["ma"] == "GD0001"
    assert thong_ke.giao_dich_nho_nhat(danh_sach)["ma"] == "GD0002"


def test_chi_theo_danh_muc_co_phan_tram():
    """Danh mục duy nhất chiếm 100% tổng chi."""
    ket_qua = thong_ke.chi_theo_danh_muc(_ba_giao_dich())
    assert len(ket_qua) == 1
    assert ket_qua[0]["ma"] == "an_uong"
    assert ket_qua[0]["tong"] == 80000
    assert ket_qua[0]["so_luong"] == 2
    assert ket_qua[0]["phan_tram"] == 100.0


def test_chi_theo_thang_sap_theo_thoi_gian():
    """Kết quả theo tháng được sắp xếp tăng dần theo thời gian."""
    ket_qua = thong_ke.chi_theo_thang(_ba_giao_dich())
    assert [muc["thang"] for muc in ket_qua] == ["2026-05", "2026-06"]
    assert ket_qua[1]["thu"] == 1000000


def test_nhan_thang():
    """Chuỗi tháng được đổi thành nhãn tiếng Việt dễ đọc."""
    assert thong_ke.nhan_thang("2026-06") == "Th6/2026"


def test_sap_xep_theo_ngay_moi_nhat_truoc():
    """Mặc định giao dịch mới nhất nằm đầu danh sách."""
    ket_qua = thong_ke.sap_xep_theo_ngay(_ba_giao_dich())
    assert ket_qua[0]["ngay"] == "2026-06-11"
    assert ket_qua[-1]["ngay"] == "2026-05-10"


# ------------------------- lọc giao dịch -------------------------

def test_loc_theo_danh_muc(du_lieu_mau):
    """Lọc theo danh mục 'nha_o' cho ra 6 giao dịch nhà ở."""
    ket_qua = thong_ke.loc_giao_dich(du_lieu_mau, danh_muc="nha_o")
    assert len(ket_qua) == 6
    for muc in ket_qua:
        assert muc["danh_muc"] == "nha_o"


def test_loc_theo_thang(du_lieu_mau):
    """Mỗi tháng trong dữ liệu mẫu có 15 giao dịch."""
    assert len(thong_ke.loc_giao_dich(du_lieu_mau, thang="2026-05")) == 15
    assert len(thong_ke.loc_giao_dich(du_lieu_mau, thang="2026-06")) == 15
    assert len(thong_ke.loc_giao_dich(du_lieu_mau, thang="2026-07")) == 15


def test_loc_theo_tu_khoa_khong_dau(du_lieu_mau):
    """Gõ 'com trua' (không dấu) vẫn tìm được 'Cơm trưa'."""
    ket_qua = thong_ke.loc_giao_dich(du_lieu_mau, tu_khoa="com trua")
    assert len(ket_qua) == 4
    for muc in ket_qua:
        assert "trưa" in muc["mo_ta"].lower()


def test_loc_theo_tu_khoa_hoa_thuong(du_lieu_mau):
    """Từ khoá viết hoa cho kết quả giống viết thường."""
    hoa = thong_ke.loc_giao_dich(du_lieu_mau, tu_khoa="XĂNG")
    thuong = thong_ke.loc_giao_dich(du_lieu_mau, tu_khoa="xang")
    assert len(hoa) == 3
    assert hoa == thuong


def test_loc_ket_hop_nhieu_dieu_kien(du_lieu_mau):
    """Kết hợp tháng + danh mục cho kết quả hẹp hơn."""
    ket_qua = thong_ke.loc_giao_dich(
        du_lieu_mau, danh_muc="nha_o", thang="2026-07")
    assert len(ket_qua) == 2


def test_loc_khong_dieu_kien_tra_ve_tat_ca(du_lieu_mau):
    """Không truyền điều kiện nào thì giữ nguyên toàn bộ danh sách."""
    assert len(thong_ke.loc_giao_dich(du_lieu_mau)) == 45


def test_danh_sach_thang(du_lieu_mau):
    """Dữ liệu mẫu trải đúng 3 tháng, mới nhất xếp trước."""
    assert thong_ke.danh_sach_thang(du_lieu_mau) == [
        "2026-07", "2026-06", "2026-05"]


# ------------------------- kiểm tra trên dữ liệu mẫu -------------------------

def test_du_lieu_mau_du_45_giao_dich(du_lieu_mau):
    """File dữ liệu mẫu phải có đúng 45 giao dịch."""
    assert len(du_lieu_mau) == 45


def test_tom_tat_du_lieu_mau(du_lieu_mau):
    """Các con số tổng hợp của dữ liệu mẫu đúng như tính tay."""
    tom_tat = thong_ke.tom_tat(du_lieu_mau)
    assert tom_tat["tong_thu"] == 32150000
    assert tom_tat["tong_chi"] == 16247000
    assert tom_tat["so_du"] == 15903000
    assert tom_tat["trung_binh_chi"] == 416590


def test_danh_muc_chi_nhieu_nhat_cua_du_lieu_mau(du_lieu_mau):
    """Danh mục chi nhiều nhất trong dữ liệu mẫu là Nhà ở."""
    ket_qua = thong_ke.chi_theo_danh_muc(du_lieu_mau)
    assert ket_qua[0]["ma"] == "nha_o"
    assert ket_qua[0]["tong"] == 9110000
    # Tổng phần trăm xấp xỉ 100 (có sai số do làm tròn 1 chữ số thập phân)
    tong_phan_tram = sum(muc["phan_tram"] for muc in ket_qua)
    assert abs(tong_phan_tram - 100) < 0.5


def test_chi_theo_thang_cua_du_lieu_mau(du_lieu_mau):
    """Tổng chi từng tháng của dữ liệu mẫu."""
    theo_thang = thong_ke.chi_theo_thang(du_lieu_mau)
    assert [muc["tong"] for muc in theo_thang] == [4485000, 5872000, 5890000]


# ------------------------- biểu đồ SVG -------------------------

def test_bieu_do_cot_ngang_sinh_svg(du_lieu_mau):
    """Biểu đồ cột ngang trả về markup SVG có đủ thanh và nhãn."""
    svg = bieu_do.bieu_do_cot_ngang(thong_ke.chi_theo_danh_muc(du_lieu_mau))
    assert svg.startswith("<svg")
    assert svg.endswith("</svg>")
    assert svg.count("<rect") == 9  # 1 nền + 8 danh mục chi
    assert "Nhà ở" in svg


def test_bieu_do_cot_doc_sinh_svg(du_lieu_mau):
    """Biểu đồ cột dọc có đúng 3 cột tương ứng 3 tháng."""
    svg = bieu_do.bieu_do_cot_doc(thong_ke.chi_theo_thang(du_lieu_mau))
    assert svg.startswith("<svg")
    assert svg.count("<rect") == 4  # 1 nền + 3 cột tháng
    assert "Th7/2026" in svg


def test_bieu_do_voi_danh_sach_rong():
    """Danh sách rỗng vẫn ra SVG hợp lệ kèm thông báo, không sinh lỗi."""
    for svg in [bieu_do.bieu_do_cot_ngang([]), bieu_do.bieu_do_cot_doc([])]:
        assert svg.startswith("<svg")
        assert "Chưa có dữ liệu" in svg


def test_bieu_do_thoat_ky_tu_dac_biet():
    """Ký tự '<' và '&' trong nhãn được thay thế an toàn cho XML."""
    svg = bieu_do.bieu_do_cot_ngang([{"ma": "khac", "ten": "A & B <c>",
                                      "tong": 1000}])
    assert "A &amp; B &lt;c&gt;" in svg
