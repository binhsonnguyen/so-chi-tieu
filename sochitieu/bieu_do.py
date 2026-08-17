"""Sinh biểu đồ dạng SVG bằng Python thuần (chỉ ghép chuỗi, không thư viện ngoài).

SVG là ảnh vector viết bằng văn bản, nên chỉ cần dùng kiến thức **xử lý chuỗi**
là có thể tự vẽ biểu đồ. Hai biểu đồ được cung cấp:

    - :func:`bieu_do_cot_ngang` : so sánh chi tiêu giữa các danh mục.
    - :func:`bieu_do_cot_doc`   : so sánh chi tiêu giữa các tháng.

Màu chữ và đường kẻ đều là màu đậm trên nền trắng để khi **in ra giấy** vẫn rõ.
"""

from sochitieu.danh_muc import mau_danh_muc
from sochitieu.thong_ke import dinh_dang_tien

MAU_MUC = "#1e4a7a"     # xanh mực - màu chủ đạo
MAU_CHU = "#1a1a1a"     # gần như đen, in rất rõ
MAU_KE = "#9aa5b1"      # đường kẻ nhạt
FONT = ("font-family=\"-apple-system, 'Segoe UI', Roboto, "
        "'Helvetica Neue', Arial, sans-serif\"")


def _thoat_xml(chuoi):
    """Thay các ký tự đặc biệt của XML để chuỗi nhúng vào SVG được an toàn."""
    if chuoi is None:
        return ""
    chuoi = str(chuoi)
    chuoi = chuoi.replace("&", "&amp;")
    chuoi = chuoi.replace("<", "&lt;")
    chuoi = chuoi.replace(">", "&gt;")
    chuoi = chuoi.replace('"', "&quot;")
    return chuoi


def _gia_tri_lon_nhat(muc):
    """Tìm giá trị lớn nhất trong danh sách mục (dùng để tự co giãn biểu đồ)."""
    lon_nhat = 0
    for phan_tu in muc:
        gia_tri = int(phan_tu.get("tong", 0))
        if gia_tri > lon_nhat:
            lon_nhat = gia_tri
    return lon_nhat


def _bieu_do_rong(chieu_rong, chieu_cao, thong_bao):
    """Vẽ một khung SVG có dòng chữ thông báo khi chưa có dữ liệu."""
    return (
        '<svg class="bieu-do" viewBox="0 0 %d %d" width="100%%" '
        'xmlns="http://www.w3.org/2000/svg" role="img">'
        '<rect x="0.5" y="0.5" width="%d" height="%d" fill="#ffffff" '
        'stroke="%s"/>'
        '<text x="%d" y="%d" text-anchor="middle" font-size="15" fill="%s" %s>'
        '%s</text></svg>'
        % (chieu_rong, chieu_cao, chieu_rong - 1, chieu_cao - 1, MAU_KE,
           chieu_rong // 2, chieu_cao // 2, MAU_CHU, FONT,
           _thoat_xml(thong_bao))
    )


def bieu_do_cot_ngang(muc):
    """Vẽ biểu đồ cột ngang từ list mục ``{"ten", "tong", "ma"}``.

    Mỗi mục là một thanh ngang: bên trái là tên danh mục, thanh màu ở giữa co
    giãn theo tỉ lệ với giá trị lớn nhất, bên phải là số tiền.
    Trả về một chuỗi markup ``<svg>...</svg>``.
    """
    if not muc:
        return _bieu_do_rong(700, 120, "Chưa có dữ liệu chi tiêu để vẽ biểu đồ.")

    # ----- Các kích thước cơ bản (đơn vị: pixel trong hệ toạ độ SVG) -----
    rong_nhan = 150      # bề rộng cột tên danh mục
    rong_gia_tri = 130   # bề rộng cột số tiền
    cao_dong = 34        # chiều cao mỗi dòng
    le_tren = 16
    rong_tong = 760
    rong_thanh_toi_da = rong_tong - rong_nhan - rong_gia_tri - 20
    cao_tong = le_tren * 2 + cao_dong * len(muc)

    lon_nhat = _gia_tri_lon_nhat(muc)

    cac_phan = []
    cac_phan.append(
        '<svg class="bieu-do" viewBox="0 0 %d %d" width="100%%" '
        'xmlns="http://www.w3.org/2000/svg" role="img">'
        '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>'
        % (rong_tong, cao_tong, rong_tong, cao_tong)
    )

    thu_tu = 0
    for phan_tu in muc:
        gia_tri = int(phan_tu.get("tong", 0))
        y = le_tren + thu_tu * cao_dong
        # Tính bề rộng thanh theo tỉ lệ, luôn để lại ít nhất 2px cho dễ thấy
        if lon_nhat > 0:
            rong_thanh = int(gia_tri * rong_thanh_toi_da / lon_nhat)
        else:
            rong_thanh = 0
        if rong_thanh < 2:
            rong_thanh = 2
        mau = mau_danh_muc(phan_tu.get("ma", ""))

        # Tên danh mục (căn phải, sát thanh)
        cac_phan.append(
            '<text x="%d" y="%d" text-anchor="end" font-size="13" fill="%s" %s>'
            '%s</text>'
            % (rong_nhan - 10, y + 18, MAU_CHU, FONT,
               _thoat_xml(phan_tu.get("ten", "")))
        )
        # Thanh màu, có viền đậm để in đen trắng vẫn phân biệt được
        cac_phan.append(
            '<rect x="%d" y="%d" width="%d" height="20" fill="%s" '
            'stroke="%s" stroke-width="0.8"/>'
            % (rong_nhan, y + 3, rong_thanh, mau, MAU_CHU)
        )
        # Số tiền ghi ngay sau thanh
        cac_phan.append(
            '<text x="%d" y="%d" font-size="13" fill="%s" %s>%s</text>'
            % (rong_nhan + rong_thanh + 8, y + 18, MAU_CHU, FONT,
               _thoat_xml(dinh_dang_tien(gia_tri)))
        )
        thu_tu = thu_tu + 1

    # Trục dọc bên trái các thanh
    cac_phan.append(
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
        % (rong_nhan, le_tren, rong_nhan, cao_tong - le_tren + 4, MAU_CHU)
    )
    cac_phan.append("</svg>")
    return "".join(cac_phan)


def bieu_do_cot_doc(muc):
    """Vẽ biểu đồ cột dọc từ list mục ``{"ten", "tong"}`` (thường là theo tháng).

    Chiều cao mỗi cột tỉ lệ với giá trị lớn nhất; giá trị được ghi phía trên
    cột và nhãn ghi phía dưới trục. Trả về chuỗi markup ``<svg>...</svg>``.
    """
    if not muc:
        return _bieu_do_rong(700, 160, "Chưa có dữ liệu theo tháng để vẽ biểu đồ.")

    rong_cot = 74        # bề rộng mỗi cột
    khoang_cach = 40     # khoảng trống giữa hai cột
    le_trai = 60
    le_phai = 30
    cao_ve = 200         # chiều cao vùng vẽ cột
    le_tren = 34         # chỗ trống phía trên để ghi số tiền
    cao_nhan = 34        # chỗ trống phía dưới để ghi nhãn tháng

    rong_tong = le_trai + le_phai + len(muc) * rong_cot + (len(muc) - 1) * khoang_cach

    # Giữ cùng bề rộng khung với biểu đồ cột ngang (760) để hai biểu đồ có cùng
    # tỉ lệ chữ khi hiển thị và khi in; phần dư được chia đều hai bên.
    RONG_CHUAN = 760
    if rong_tong < RONG_CHUAN:
        le_trai = le_trai + (RONG_CHUAN - rong_tong) // 2
        rong_tong = RONG_CHUAN

    cao_tong = le_tren + cao_ve + cao_nhan
    day = le_tren + cao_ve  # toạ độ y của trục hoành

    lon_nhat = _gia_tri_lon_nhat(muc)

    cac_phan = []
    cac_phan.append(
        '<svg class="bieu-do" viewBox="0 0 %d %d" width="100%%" '
        'xmlns="http://www.w3.org/2000/svg" role="img">'
        '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>'
        % (rong_tong, cao_tong, rong_tong, cao_tong)
    )

    # Ba đường kẻ ngang tham chiếu (25%, 50%, 75%) cho dễ đọc giá trị
    for phan in [0.25, 0.5, 0.75]:
        y = day - int(cao_ve * phan)
        cac_phan.append(
            '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" '
            'stroke-width="0.7" stroke-dasharray="4 4"/>'
            % (le_trai, y,
               le_trai + len(muc) * rong_cot + (len(muc) - 1) * khoang_cach + 10,
               y, MAU_KE)
        )

    thu_tu = 0
    for phan_tu in muc:
        gia_tri = int(phan_tu.get("tong", 0))
        x = le_trai + thu_tu * (rong_cot + khoang_cach)
        if lon_nhat > 0:
            cao_cot = int(gia_tri * cao_ve / lon_nhat)
        else:
            cao_cot = 0
        if cao_cot < 2:
            cao_cot = 2
        y = day - cao_cot
        mau = phan_tu.get("mau", MAU_MUC)

        cac_phan.append(
            '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" '
            'stroke="%s" stroke-width="0.8"/>'
            % (x, y, rong_cot, cao_cot, mau, MAU_CHU)
        )
        # Số tiền phía trên cột
        cac_phan.append(
            '<text x="%d" y="%d" text-anchor="middle" font-size="12" '
            'fill="%s" %s>%s</text>'
            % (x + rong_cot // 2, y - 8, MAU_CHU, FONT,
               _thoat_xml(dinh_dang_tien(gia_tri)))
        )
        # Nhãn tháng phía dưới trục
        cac_phan.append(
            '<text x="%d" y="%d" text-anchor="middle" font-size="13" '
            'fill="%s" %s>%s</text>'
            % (x + rong_cot // 2, day + 22, MAU_CHU, FONT,
               _thoat_xml(phan_tu.get("ten", "")))
        )
        thu_tu = thu_tu + 1

    # Trục hoành và trục tung
    cac_phan.append(
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>'
        % (le_trai - 12, day,
           le_trai + len(muc) * rong_cot + (len(muc) - 1) * khoang_cach + 10,
           day, MAU_CHU)
    )
    cac_phan.append(
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>'
        % (le_trai - 12, le_tren - 10, le_trai - 12, day, MAU_CHU)
    )
    cac_phan.append("</svg>")
    return "".join(cac_phan)
