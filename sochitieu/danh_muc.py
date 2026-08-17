"""Cấu hình danh mục thu/chi của ứng dụng Sổ Chi Tiêu.

Toàn bộ danh mục được lưu trong một *dictionary* duy nhất tên là ``DANH_MUC``.
Khoá (key) là mã danh mục viết không dấu, giá trị (value) là một dictionary con
gồm: tên tiếng Việt, mã màu hex dùng cho biểu đồ và một biểu tượng (emoji).
"""

# Dictionary cấu hình danh mục: ma -> {ten, mau, bieu_tuong, loai}
DANH_MUC = {
    # ----- Các danh mục CHI -----
    "an_uong": {"ten": "Ăn uống", "mau": "#c0392b", "bieu_tuong": "🍜", "loai": "chi"},
    "di_chuyen": {"ten": "Di chuyển", "mau": "#d35400", "bieu_tuong": "🛵", "loai": "chi"},
    "nha_o": {"ten": "Nhà ở", "mau": "#8e44ad", "bieu_tuong": "🏠", "loai": "chi"},
    "hoc_tap": {"ten": "Học tập", "mau": "#1e4a7a", "bieu_tuong": "📚", "loai": "chi"},
    "giai_tri": {"ten": "Giải trí", "mau": "#16a085", "bieu_tuong": "🎬", "loai": "chi"},
    "suc_khoe": {"ten": "Sức khoẻ", "mau": "#2980b9", "bieu_tuong": "💊", "loai": "chi"},
    "mua_sam": {"ten": "Mua sắm", "mau": "#b7950b", "bieu_tuong": "🛍️", "loai": "chi"},
    "khac": {"ten": "Khác", "mau": "#7f8c8d", "bieu_tuong": "📦", "loai": "chi"},
    # ----- Các danh mục THU -----
    "luong": {"ten": "Lương", "mau": "#27ae60", "bieu_tuong": "💰", "loai": "thu"},
    "thu_khac": {"ten": "Thu khác", "mau": "#2e8b57", "bieu_tuong": "🎁", "loai": "thu"},
}

# Hai loại giao dịch được phép
CAC_LOAI = {
    "thu": "Thu nhập",
    "chi": "Chi tiêu",
}

MAU_MAC_DINH = "#7f8c8d"


def danh_sach_ma():
    """Trả về list mã của tất cả danh mục (theo đúng thứ tự khai báo)."""
    return list(DANH_MUC.keys())


def ten_danh_muc(ma):
    """Trả về tên tiếng Việt của một mã danh mục.

    Nếu mã không tồn tại thì trả về chính mã đó để giao diện không bị trống.
    """
    if ma in DANH_MUC:
        return DANH_MUC[ma]["ten"]
    return ma


def mau_danh_muc(ma):
    """Trả về mã màu hex của một danh mục, dùng cho biểu đồ SVG."""
    if ma in DANH_MUC:
        return DANH_MUC[ma]["mau"]
    return MAU_MAC_DINH


def bieu_tuong_danh_muc(ma):
    """Trả về biểu tượng (emoji) của một danh mục."""
    if ma in DANH_MUC:
        return DANH_MUC[ma]["bieu_tuong"]
    return "❓"


def danh_muc_theo_loai(loai):
    """Trả về list các cặp (ma, ten) của những danh mục thuộc một loại.

    Tham số ``loai`` nhận giá trị "thu" hoặc "chi". Dùng cho ô chọn trong form.
    """
    ket_qua = []
    for ma in DANH_MUC:
        if DANH_MUC[ma]["loai"] == loai:
            ket_qua.append((ma, DANH_MUC[ma]["ten"]))
    return ket_qua


def ten_loai(loai):
    """Trả về tên tiếng Việt của loại giao dịch ("thu"/"chi")."""
    return CAC_LOAI.get(loai, loai)
