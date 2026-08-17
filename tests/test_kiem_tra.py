"""Kiểm thử module ``sochitieu.kiem_tra`` (phần kiểm tra dữ liệu nhập)."""

from datetime import date, timedelta

import pytest

from sochitieu.kiem_tra import (
    LoiDuLieu,
    kiem_tra_danh_muc,
    kiem_tra_loai,
    kiem_tra_mo_ta,
    kiem_tra_ngay,
    kiem_tra_so_tien,
    lam_sach_chuoi,
    tao_giao_dich,
)


# ------------------------- lam_sach_chuoi -------------------------

def test_lam_sach_chuoi_bo_khoang_trang_thua():
    """Chuỗi nhiều khoảng trắng phải được gộp lại và cắt hai đầu."""
    assert lam_sach_chuoi("  Cơm    trưa  ") == "Cơm trưa"


def test_lam_sach_chuoi_voi_none():
    """Giá trị None phải trở thành chuỗi rỗng, không sinh lỗi."""
    assert lam_sach_chuoi(None) == ""


# ------------------------- kiem_tra_so_tien -------------------------

def test_so_tien_dang_so_nguyen_hop_le():
    """Số nguyên dương được giữ nguyên."""
    assert kiem_tra_so_tien(45000) == 45000


@pytest.mark.parametrize("nhap", ["45000", "45.000", "45,000", " 45000 ", "45 000"])
def test_so_tien_chap_nhan_cac_cach_viet(nhap):
    """Các cách viết quen thuộc của người Việt đều cho ra 45000."""
    assert kiem_tra_so_tien(nhap) == 45000


def test_so_tien_tu_choi_chu_cai():
    """Chuỗi có chữ cái bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_so_tien("bốn lăm nghìn")


def test_so_tien_tu_choi_so_am():
    """Số âm bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_so_tien("-5000")


def test_so_tien_tu_choi_so_khong():
    """Số 0 bị từ chối vì giao dịch phải có giá trị."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_so_tien(0)


def test_so_tien_tu_choi_chuoi_rong():
    """Chuỗi rỗng bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_so_tien("   ")


def test_so_tien_tu_choi_qua_lon():
    """Số tiền vượt mức tối đa (1 tỷ) bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_so_tien("2.000.000.000")


# ------------------------- kiem_tra_ngay -------------------------

def test_ngay_hop_le():
    """Ngày đúng định dạng YYYY-MM-DD được trả về nguyên dạng."""
    assert kiem_tra_ngay("2026-06-03") == "2026-06-03"


def test_ngay_sai_dinh_dang():
    """Định dạng kiểu 03/06/2026 bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_ngay("03/06/2026")


def test_ngay_khong_ton_tai_trong_lich():
    """Ngày 31/02 không tồn tại nên bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_ngay("2026-02-31")


def test_ngay_tuong_lai_bi_tu_choi():
    """Ngày cách hôm nay 10 ngày trong tương lai bị từ chối."""
    tuong_lai = (date.today() + timedelta(days=10)).isoformat()
    with pytest.raises(LoiDuLieu):
        kiem_tra_ngay(tuong_lai)


def test_ngay_rong_bi_tu_choi():
    """Ngày để trống bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_ngay("")


# ------------------------- kiem_tra_mo_ta -------------------------

def test_mo_ta_hop_le_duoc_lam_sach():
    """Mô tả hợp lệ được cắt khoảng trắng dư."""
    assert kiem_tra_mo_ta("  Cơm trưa văn phòng ") == "Cơm trưa văn phòng"


def test_mo_ta_rong_bi_tu_choi():
    """Mô tả rỗng bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_mo_ta("     ")


def test_mo_ta_qua_dai_bi_tu_choi():
    """Mô tả dài hơn 100 ký tự bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_mo_ta("a" * 101)


# ------------------------- danh mục và loại -------------------------

def test_danh_muc_hop_le():
    """Mã danh mục có trong cấu hình được chấp nhận."""
    assert kiem_tra_danh_muc("an_uong") == "an_uong"


def test_danh_muc_la_bi_tu_choi():
    """Danh mục không có trong hệ thống bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_danh_muc("du_lich_sao_hoa")


def test_loai_hop_le_khong_phan_biet_hoa_thuong():
    """Loại giao dịch viết hoa vẫn được chấp nhận."""
    assert kiem_tra_loai("CHI") == "chi"


def test_loai_la_bi_tu_choi():
    """Loại giao dịch lạ bị từ chối."""
    with pytest.raises(LoiDuLieu):
        kiem_tra_loai("vay_no")


# ------------------------- tao_giao_dich -------------------------

def test_tao_giao_dich_thanh_cong():
    """Dữ liệu form hợp lệ tạo ra dictionary giao dịch chuẩn hoá."""
    ket_qua = tao_giao_dich({
        "ngay": "2026-06-03",
        "loai": "chi",
        "danh_muc": "an_uong",
        "mo_ta": "  Cơm trưa  văn phòng ",
        "so_tien": "45.000",
    })
    assert ket_qua["ngay"] == "2026-06-03"
    assert ket_qua["danh_muc"] == "an_uong"
    assert ket_qua["mo_ta"] == "Cơm trưa văn phòng"
    assert ket_qua["so_tien"] == 45000
    assert ket_qua["loai"] == "chi"


def test_tao_giao_dich_danh_muc_lech_loai():
    """Danh mục 'luong' (thu) không dùng được cho giao dịch loại 'chi'."""
    with pytest.raises(LoiDuLieu):
        tao_giao_dich({
            "ngay": "2026-06-03",
            "loai": "chi",
            "danh_muc": "luong",
            "mo_ta": "Sai loại",
            "so_tien": "100000",
        })


def test_tao_giao_dich_thieu_truong():
    """Thiếu số tiền thì sinh LoiDuLieu chứ không sinh KeyError."""
    with pytest.raises(LoiDuLieu):
        tao_giao_dich({
            "ngay": "2026-06-03",
            "loai": "chi",
            "danh_muc": "an_uong",
            "mo_ta": "Thiếu số tiền",
        })
