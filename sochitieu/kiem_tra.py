"""Làm sạch và kiểm tra dữ liệu người dùng nhập vào (validation).

Mọi hàm trong module này đều tuân theo một quy ước chung:
    - Nếu dữ liệu hợp lệ  -> trả về giá trị đã được chuẩn hoá.
    - Nếu dữ liệu sai      -> sinh (raise) ngoại lệ ``LoiDuLieu`` với thông báo
      tiếng Việt để giao diện hiển thị trực tiếp cho người dùng.

Nhờ quy ước này, phần route trong ``app.py`` chỉ cần một khối ``try/except``
duy nhất là bắt được toàn bộ lỗi nhập liệu.
"""

from datetime import date, datetime, timedelta

from sochitieu.danh_muc import CAC_LOAI, DANH_MUC

# Độ dài tối đa của mô tả giao dịch
DAI_TOI_DA_MO_TA = 100

# Số tiền tối đa cho một giao dịch (1 tỷ đồng) - tránh nhập sai quá lớn
SO_TIEN_TOI_DA = 1_000_000_000

# Định dạng ngày dùng trong toàn bộ ứng dụng
DINH_DANG_NGAY = "%Y-%m-%d"


class LoiDuLieu(Exception):
    """Ngoại lệ riêng của ứng dụng, báo hiệu dữ liệu nhập không hợp lệ."""


def lam_sach_chuoi(chuoi):
    """Làm sạch một chuỗi do người dùng nhập.

    Công việc: đổi ``None`` thành chuỗi rỗng, cắt khoảng trắng hai đầu và
    gộp nhiều khoảng trắng liên tiếp bên trong thành một khoảng trắng.

    Ví dụ: ``"  Cơm    trưa  "`` -> ``"Cơm trưa"``.
    """
    if chuoi is None:
        return ""
    # Ép về chuỗi để hàm dùng được cả khi nhận vào số
    chuoi = str(chuoi)
    # split() không tham số sẽ tách theo mọi loại khoảng trắng và bỏ ô rỗng
    cac_tu = chuoi.split()
    return " ".join(cac_tu)


def kiem_tra_mo_ta(mo_ta):
    """Kiểm tra mô tả giao dịch.

    Yêu cầu: không được rỗng và không dài quá ``DAI_TOI_DA_MO_TA`` ký tự.
    Trả về mô tả đã làm sạch.
    """
    sach = lam_sach_chuoi(mo_ta)
    if sach == "":
        raise LoiDuLieu("Mô tả không được để trống.")
    if len(sach) > DAI_TOI_DA_MO_TA:
        raise LoiDuLieu(
            "Mô tả quá dài, tối đa %d ký tự (bạn đã nhập %d ký tự)."
            % (DAI_TOI_DA_MO_TA, len(sach))
        )
    return sach


def kiem_tra_so_tien(so_tien):
    """Kiểm tra số tiền và trả về một số nguyên (đơn vị đồng).

    Chấp nhận các cách viết quen thuộc của người Việt::

        "45000"    -> 45000
        "45.000"   -> 45000
        "45,000"   -> 45000
        " 45 000 " -> 45000
        45000      -> 45000

    Từ chối: chuỗi rỗng, có chữ cái, số âm, số 0 và số quá lớn.
    """
    # Trường hợp người dùng (hoặc test) truyền vào sẵn kiểu số
    if isinstance(so_tien, bool):
        raise LoiDuLieu("Số tiền không hợp lệ.")
    if isinstance(so_tien, int):
        nguyen = so_tien
    else:
        sach = lam_sach_chuoi(so_tien)
        if sach == "":
            raise LoiDuLieu("Số tiền không được để trống.")
        # Bỏ các dấu phân cách nghìn thường gặp: dấu chấm, dấu phẩy, khoảng trắng
        rut_gon = ""
        for ky_tu in sach:
            if ky_tu in "., ":
                continue
            rut_gon = rut_gon + ky_tu
        if rut_gon == "":
            raise LoiDuLieu("Số tiền không được để trống.")
        # Chỉ chấp nhận toàn chữ số -> tự động loại bỏ chữ cái và dấu trừ
        if not rut_gon.isdigit():
            raise LoiDuLieu(
                "Số tiền phải là số nguyên dương, ví dụ: 45000 hoặc 45.000."
            )
        nguyen = int(rut_gon)

    if nguyen <= 0:
        raise LoiDuLieu("Số tiền phải lớn hơn 0.")
    if nguyen > SO_TIEN_TOI_DA:
        raise LoiDuLieu(
            "Số tiền quá lớn, tối đa %d đồng." % SO_TIEN_TOI_DA
        )
    return nguyen


def kiem_tra_ngay(ngay):
    """Kiểm tra ngày giao dịch theo định dạng ``YYYY-MM-DD``.

    Dùng ``datetime.strptime`` nên các ngày không tồn tại như ``2026-02-31``
    cũng bị phát hiện. Ngày ở tương lai quá 1 ngày so với hôm nay bị từ chối.
    Trả về chuỗi ngày đã chuẩn hoá.
    """
    sach = lam_sach_chuoi(ngay)
    if sach == "":
        raise LoiDuLieu("Ngày không được để trống.")
    try:
        doi_tuong_ngay = datetime.strptime(sach, DINH_DANG_NGAY).date()
    except ValueError:
        raise LoiDuLieu(
            "Ngày không hợp lệ, cần đúng định dạng YYYY-MM-DD (ví dụ 2026-06-03)."
        )

    hom_nay = date.today()
    if doi_tuong_ngay > hom_nay + timedelta(days=1):
        raise LoiDuLieu("Ngày giao dịch không được ở tương lai.")
    if doi_tuong_ngay.year < 2000:
        raise LoiDuLieu("Ngày giao dịch quá xa trong quá khứ (trước năm 2000).")
    return doi_tuong_ngay.strftime(DINH_DANG_NGAY)


def kiem_tra_danh_muc(ma):
    """Kiểm tra mã danh mục có nằm trong cấu hình ``DANH_MUC`` hay không."""
    sach = lam_sach_chuoi(ma)
    if sach == "":
        raise LoiDuLieu("Bạn chưa chọn danh mục.")
    if sach not in DANH_MUC:
        raise LoiDuLieu("Danh mục '%s' không tồn tại trong hệ thống." % sach)
    return sach


def kiem_tra_loai(loai):
    """Kiểm tra loại giao dịch, chỉ chấp nhận "thu" hoặc "chi"."""
    sach = lam_sach_chuoi(loai).lower()
    if sach == "":
        raise LoiDuLieu("Bạn chưa chọn loại giao dịch.")
    if sach not in CAC_LOAI:
        raise LoiDuLieu("Loại giao dịch phải là 'thu' hoặc 'chi'.")
    return sach


def tao_giao_dich(du_lieu_tho):
    """Gộp tất cả bước kiểm tra để tạo một giao dịch hoàn chỉnh.

    Tham số ``du_lieu_tho`` là dictionary lấy từ form (các giá trị đều là
    chuỗi). Kết quả trả về là dictionary giao dịch đã chuẩn hoá, chưa có mã
    (mã sẽ do module ``luu_tru`` sinh ra khi lưu).

    Ngoài ra hàm còn kiểm tra tính hợp lý: danh mục "thu" không dùng cho giao
    dịch loại "chi" và ngược lại.
    """
    if not isinstance(du_lieu_tho, dict):
        raise LoiDuLieu("Dữ liệu gửi lên không đúng định dạng.")

    ngay = kiem_tra_ngay(du_lieu_tho.get("ngay"))
    loai = kiem_tra_loai(du_lieu_tho.get("loai"))
    ma_danh_muc = kiem_tra_danh_muc(du_lieu_tho.get("danh_muc"))
    mo_ta = kiem_tra_mo_ta(du_lieu_tho.get("mo_ta"))
    so_tien = kiem_tra_so_tien(du_lieu_tho.get("so_tien"))

    if DANH_MUC[ma_danh_muc]["loai"] != loai:
        raise LoiDuLieu(
            "Danh mục '%s' không dùng được cho giao dịch loại '%s'."
            % (DANH_MUC[ma_danh_muc]["ten"], CAC_LOAI[loai])
        )

    return {
        "ma": "",
        "ngay": ngay,
        "danh_muc": ma_danh_muc,
        "mo_ta": mo_ta,
        "so_tien": so_tien,
        "loai": loai,
    }
