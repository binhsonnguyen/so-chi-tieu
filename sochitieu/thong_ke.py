"""Các hàm thống kê viết bằng **Python thuần** (list, dictionary, vòng lặp).

Module này cố tình không dùng thư viện ngoài (pandas, numpy) nhằm thể hiện rõ
cách tự tính toán thống kê bằng kiến thức Python nền tảng. Mọi phép chia đều
được bảo vệ để không xảy ra ``ZeroDivisionError`` khi danh sách rỗng.
"""

import unicodedata

from sochitieu.danh_muc import ten_danh_muc

# Tên tháng tiếng Việt dùng cho nhãn biểu đồ
TEN_THANG = {
    "01": "Th1", "02": "Th2", "03": "Th3", "04": "Th4",
    "05": "Th5", "06": "Th6", "07": "Th7", "08": "Th8",
    "09": "Th9", "10": "Th10", "11": "Th11", "12": "Th12",
}


def dinh_dang_tien(so):
    """Định dạng số tiền theo kiểu Việt Nam: ``45000`` -> ``"45.000 ₫"``.

    Dùng dấu chấm làm dấu phân cách hàng nghìn. Nếu giá trị truyền vào không
    phải số thì trả về ``"0 ₫"`` để giao diện không bị lỗi.
    """
    try:
        nguyen = int(so)
    except (TypeError, ValueError):
        return "0 ₫"
    am = nguyen < 0
    chuoi = "{:,}".format(abs(nguyen)).replace(",", ".")
    if am:
        return "-" + chuoi + " ₫"
    return chuoi + " ₫"


def bo_dau(chuoi):
    """Bỏ dấu tiếng Việt và chuyển về chữ thường.

    Cách làm: tách ký tự thành chữ gốc + dấu bằng ``unicodedata.normalize`` ở
    dạng NFD, sau đó loại bỏ mọi ký tự dấu (loại "Mn" - Mark, nonspacing).
    Riêng chữ "đ" không có dạng tách nên phải thay bằng tay.

    Ví dụ: ``"Cơm trưa Đại học"`` -> ``"com trua dai hoc"``.
    """
    if chuoi is None:
        return ""
    chuoi = str(chuoi).lower()
    chuoi = chuoi.replace("đ", "d")
    dang_tach = unicodedata.normalize("NFD", chuoi)
    ket_qua = ""
    for ky_tu in dang_tach:
        if unicodedata.category(ky_tu) != "Mn":
            ket_qua = ket_qua + ky_tu
    return unicodedata.normalize("NFC", ket_qua)


def thang_cua(giao_dich):
    """Lấy phần tháng ``YYYY-MM`` từ ngày của một giao dịch."""
    ngay = str(giao_dich.get("ngay", ""))
    return ngay[:7]


def nhan_thang(chuoi_thang):
    """Đổi ``"2026-06"`` thành nhãn dễ đọc ``"Th6/2026"``."""
    if len(chuoi_thang) != 7:
        return chuoi_thang
    nam = chuoi_thang[:4]
    thang = chuoi_thang[5:7]
    return "%s/%s" % (TEN_THANG.get(thang, thang), nam)


def tong_theo_loai(danh_sach, loai):
    """Tính tổng số tiền của các giao dịch thuộc một loại ("thu"/"chi")."""
    tong = 0
    for giao_dich in danh_sach:
        if giao_dich.get("loai") == loai:
            tong = tong + int(giao_dich.get("so_tien", 0))
    return tong


def tinh_so_du(danh_sach):
    """Tính số dư = tổng thu - tổng chi (có thể âm)."""
    return tong_theo_loai(danh_sach, "thu") - tong_theo_loai(danh_sach, "chi")


def chi_danh_sach_chi(danh_sach):
    """Trả về list chỉ gồm các giao dịch loại "chi"."""
    ket_qua = []
    for giao_dich in danh_sach:
        if giao_dich.get("loai") == "chi":
            ket_qua.append(giao_dich)
    return ket_qua


def trung_binh_chi(danh_sach):
    """Tính số tiền chi trung bình mỗi giao dịch (làm tròn về số nguyên).

    Nếu không có giao dịch chi nào thì trả về 0 (tránh ZeroDivisionError).
    """
    cac_chi = chi_danh_sach_chi(danh_sach)
    if len(cac_chi) == 0:
        return 0
    return round(tong_theo_loai(cac_chi, "chi") / len(cac_chi))


def giao_dich_lon_nhat(danh_sach, loai="chi"):
    """Tìm giao dịch có số tiền lớn nhất trong một loại. Rỗng -> ``None``."""
    tot_nhat = None
    for giao_dich in danh_sach:
        if giao_dich.get("loai") != loai:
            continue
        if tot_nhat is None or int(giao_dich.get("so_tien", 0)) > int(tot_nhat["so_tien"]):
            tot_nhat = giao_dich
    return tot_nhat


def giao_dich_nho_nhat(danh_sach, loai="chi"):
    """Tìm giao dịch có số tiền nhỏ nhất trong một loại. Rỗng -> ``None``."""
    tot_nhat = None
    for giao_dich in danh_sach:
        if giao_dich.get("loai") != loai:
            continue
        if tot_nhat is None or int(giao_dich.get("so_tien", 0)) < int(tot_nhat["so_tien"]):
            tot_nhat = giao_dich
    return tot_nhat


def chi_theo_danh_muc(danh_sach):
    """Tổng hợp tiền chi theo từng danh mục.

    Trả về list dictionary, mỗi phần tử gồm::

        {"ma": "an_uong", "ten": "Ăn uống", "tong": 1200000,
         "so_luong": 12, "phan_tram": 35.7}

    Danh sách được sắp xếp giảm dần theo tổng tiền. Khi tổng chi bằng 0 thì
    ``phan_tram`` của mọi danh mục là 0.
    """
    gom = {}  # dictionary trung gian: ma danh muc -> [tong, so luong]
    for giao_dich in danh_sach:
        if giao_dich.get("loai") != "chi":
            continue
        ma = giao_dich.get("danh_muc", "khac")
        if ma not in gom:
            gom[ma] = [0, 0]
        gom[ma][0] = gom[ma][0] + int(giao_dich.get("so_tien", 0))
        gom[ma][1] = gom[ma][1] + 1

    tong_chi = 0
    for ma in gom:
        tong_chi = tong_chi + gom[ma][0]

    ket_qua = []
    for ma in gom:
        if tong_chi > 0:
            phan_tram = round(gom[ma][0] * 100 / tong_chi, 1)
        else:
            phan_tram = 0.0
        ket_qua.append({
            "ma": ma,
            "ten": ten_danh_muc(ma),
            "tong": gom[ma][0],
            "so_luong": gom[ma][1],
            "phan_tram": phan_tram,
        })
    # Sắp xếp giảm dần theo tổng tiền
    ket_qua.sort(key=lambda muc: muc["tong"], reverse=True)
    return ket_qua


def chi_theo_thang(danh_sach):
    """Tổng hợp thu - chi theo từng tháng, sắp xếp tăng dần theo thời gian.

    Mỗi phần tử trả về::

        {"thang": "2026-06", "ten": "Th6/2026", "tong": 3500000,
         "thu": 6000000, "so_luong": 15}

    Khoá ``tong`` là tổng **chi** của tháng (dùng cho biểu đồ cột dọc).
    """
    gom = {}  # thang -> [chi, thu, so luong giao dich chi]
    for giao_dich in danh_sach:
        thang = thang_cua(giao_dich)
        if thang == "":
            continue
        if thang not in gom:
            gom[thang] = [0, 0, 0]
        so_tien = int(giao_dich.get("so_tien", 0))
        if giao_dich.get("loai") == "chi":
            gom[thang][0] = gom[thang][0] + so_tien
            gom[thang][2] = gom[thang][2] + 1
        else:
            gom[thang][1] = gom[thang][1] + so_tien

    ket_qua = []
    for thang in sorted(gom.keys()):
        ket_qua.append({
            "thang": thang,
            "ten": nhan_thang(thang),
            "tong": gom[thang][0],
            "thu": gom[thang][1],
            "so_luong": gom[thang][2],
        })
    return ket_qua


def danh_sach_thang(danh_sach):
    """Trả về list các tháng ``YYYY-MM`` có trong dữ liệu, mới nhất trước."""
    cac_thang = []
    for giao_dich in danh_sach:
        thang = thang_cua(giao_dich)
        if thang != "" and thang not in cac_thang:
            cac_thang.append(thang)
    cac_thang.sort(reverse=True)
    return cac_thang


def loc_giao_dich(giao_dich, danh_muc=None, thang=None, tu_khoa=None):
    """Lọc danh sách giao dịch theo danh mục, tháng và từ khoá mô tả.

    - ``danh_muc``: mã danh mục, ví dụ ``"an_uong"``.
    - ``thang``   : chuỗi ``"YYYY-MM"``.
    - ``tu_khoa`` : tìm trong mô tả, **không phân biệt hoa/thường và không
      phân biệt dấu** (nhờ hàm :func:`bo_dau`), nên gõ "com trua" vẫn tìm
      thấy "Cơm trưa".

    Tham số nào để trống (``None`` hoặc chuỗi rỗng) thì bỏ qua điều kiện đó.
    """
    ket_qua = []
    tu_khoa_sach = bo_dau(tu_khoa).strip() if tu_khoa else ""

    for muc in giao_dich:
        if danh_muc and muc.get("danh_muc") != danh_muc:
            continue
        if thang and thang_cua(muc) != thang:
            continue
        if tu_khoa_sach and tu_khoa_sach not in bo_dau(muc.get("mo_ta", "")):
            continue
        ket_qua.append(muc)
    return ket_qua


def sap_xep_theo_ngay(danh_sach, giam_dan=True):
    """Sắp xếp giao dịch theo ngày (mặc định mới nhất lên đầu).

    Khi trùng ngày thì dùng mã giao dịch để thứ tự luôn ổn định.
    """
    ban_sao = list(danh_sach)
    ban_sao.sort(
        key=lambda muc: (str(muc.get("ngay", "")), str(muc.get("ma", ""))),
        reverse=giam_dan,
    )
    return ban_sao


def tom_tat(danh_sach):
    """Gộp các số liệu tóm tắt thường dùng thành một dictionary.

    Gồm: tổng thu, tổng chi, số dư, số giao dịch, trung bình chi.
    """
    return {
        "tong_thu": tong_theo_loai(danh_sach, "thu"),
        "tong_chi": tong_theo_loai(danh_sach, "chi"),
        "so_du": tinh_so_du(danh_sach),
        "so_giao_dich": len(danh_sach),
        "trung_binh_chi": trung_binh_chi(danh_sach),
    }
