"""Đọc và ghi dữ liệu giao dịch (file JSON) + xuất báo cáo CSV.

Nguyên tắc của module: **không bao giờ làm sập ứng dụng vì file**. File thiếu,
file rỗng, file hỏng hay không có quyền đọc đều được bắt bằng ``try/except`` và
trả về một cấu trúc dữ liệu rỗng nhưng hợp lệ.
"""

import csv
import io
import json
import os

PHIEN_BAN = "1.0"

# Các cột của file CSV xuất ra
COT_CSV = ["Mã", "Ngày", "Danh mục", "Mô tả", "Loại", "Số tiền"]


def cau_truc_rong():
    """Trả về cấu trúc dữ liệu rỗng nhưng hợp lệ của ứng dụng."""
    return {"phien_ban": PHIEN_BAN, "giao_dich": []}


def _chuan_hoa(du_lieu):
    """Kiểm tra và sửa lại cấu trúc dữ liệu vừa đọc từ file (hàm nội bộ).

    Bảo đảm luôn có khoá ``phien_ban`` và khoá ``giao_dich`` là một list.
    """
    if not isinstance(du_lieu, dict):
        return cau_truc_rong()
    ket_qua = cau_truc_rong()
    ket_qua["phien_ban"] = du_lieu.get("phien_ban", PHIEN_BAN)
    danh_sach = du_lieu.get("giao_dich", [])
    if not isinstance(danh_sach, list):
        return ket_qua
    # Chỉ giữ lại những phần tử là dictionary có đủ khoá cần thiết
    for phan_tu in danh_sach:
        if isinstance(phan_tu, dict) and "so_tien" in phan_tu and "loai" in phan_tu:
            ket_qua["giao_dich"].append(phan_tu)
    return ket_qua


def doc_du_lieu(duong_dan):
    """Đọc file JSON và trả về dictionary dữ liệu.

    Bắt các lỗi thường gặp:
        - ``FileNotFoundError``   : chưa có file dữ liệu (lần chạy đầu tiên).
        - ``json.JSONDecodeError``: file rỗng hoặc nội dung JSON bị hỏng.
        - ``PermissionError``     : không có quyền đọc file.
        - ``OSError``             : các lỗi hệ thống khác.

    Trong mọi trường hợp lỗi, hàm in một dòng cảnh báo và trả về cấu trúc rỗng.
    """
    try:
        with open(duong_dan, "r", encoding="utf-8") as tep:
            du_lieu = json.load(tep)
    except FileNotFoundError:
        print("[Cảnh báo] Không tìm thấy file dữ liệu:", duong_dan)
        return cau_truc_rong()
    except json.JSONDecodeError:
        print("[Cảnh báo] File dữ liệu rỗng hoặc bị hỏng:", duong_dan)
        return cau_truc_rong()
    except PermissionError:
        print("[Cảnh báo] Không có quyền đọc file dữ liệu:", duong_dan)
        return cau_truc_rong()
    except OSError as loi:
        print("[Cảnh báo] Lỗi hệ thống khi đọc file:", loi)
        return cau_truc_rong()
    return _chuan_hoa(du_lieu)


def ghi_du_lieu(duong_dan, du_lieu):
    """Ghi dictionary dữ liệu xuống file JSON một cách an toàn.

    Cách làm: ghi ra file tạm ``<tên>.tmp`` trước, sau đó dùng ``os.replace``
    để thay thế file cũ. Nhờ vậy nếu máy tắt giữa lúc ghi thì file dữ liệu gốc
    vẫn còn nguyên. Trả về ``True`` nếu ghi thành công, ``False`` nếu lỗi.
    """
    thu_muc = os.path.dirname(os.path.abspath(duong_dan))
    tep_tam = duong_dan + ".tmp"
    try:
        # Tạo thư mục chứa nếu chưa có
        if thu_muc and not os.path.isdir(thu_muc):
            os.makedirs(thu_muc, exist_ok=True)
        with open(tep_tam, "w", encoding="utf-8") as tep:
            json.dump(du_lieu, tep, ensure_ascii=False, indent=2)
        os.replace(tep_tam, duong_dan)
        return True
    except (PermissionError, OSError) as loi:
        print("[Cảnh báo] Không ghi được file dữ liệu:", loi)
        # Dọn file tạm nếu còn sót lại
        try:
            if os.path.exists(tep_tam):
                os.remove(tep_tam)
        except OSError:
            pass
        return False


def sinh_ma_moi(danh_sach_giao_dich):
    """Sinh mã giao dịch mới dạng ``GD`` + 4 chữ số, ví dụ ``GD0007``.

    Mã mới bằng số lớn nhất đang có cộng 1, nhờ vậy mã không bị trùng dù người
    dùng đã xoá bớt giao dịch ở giữa.
    """
    lon_nhat = 0
    for giao_dich in danh_sach_giao_dich:
        ma = str(giao_dich.get("ma", ""))
        phan_so = ma[2:]  # bỏ hai chữ "GD" ở đầu
        if ma[:2].upper() == "GD" and phan_so.isdigit():
            so = int(phan_so)
            if so > lon_nhat:
                lon_nhat = so
    return "GD%04d" % (lon_nhat + 1)


def them_giao_dich(du_lieu, giao_dich):
    """Thêm một giao dịch vào dữ liệu và tự sinh mã cho nó.

    Hàm sửa trực tiếp trên ``du_lieu`` và trả về giao dịch đã được gắn mã.
    """
    if "giao_dich" not in du_lieu or not isinstance(du_lieu["giao_dich"], list):
        du_lieu["giao_dich"] = []
    moi = dict(giao_dich)  # sao chép để không ảnh hưởng dữ liệu gọi vào
    moi["ma"] = sinh_ma_moi(du_lieu["giao_dich"])
    du_lieu["giao_dich"].append(moi)
    return moi


def tim_giao_dich(danh_sach_giao_dich, ma):
    """Tìm một giao dịch theo mã. Trả về dictionary hoặc ``None``."""
    for giao_dich in danh_sach_giao_dich:
        if giao_dich.get("ma") == ma:
            return giao_dich
    return None


def xoa_giao_dich(du_lieu, ma):
    """Xoá giao dịch theo mã.

    Trả về ``True`` nếu đã xoá được, ``False`` nếu mã không tồn tại (không sinh
    lỗi để ứng dụng chỉ cần hiện thông báo cảnh báo).
    """
    danh_sach = du_lieu.get("giao_dich", [])
    con_lai = []
    da_xoa = False
    for giao_dich in danh_sach:
        if giao_dich.get("ma") == ma and not da_xoa:
            da_xoa = True
            continue
        con_lai.append(giao_dich)
    du_lieu["giao_dich"] = con_lai
    return da_xoa


def _dong_csv(giao_dich, ten_danh_muc, ten_loai):
    """Chuyển một giao dịch thành list các ô của một dòng CSV (hàm nội bộ)."""
    return [
        giao_dich.get("ma", ""),
        giao_dich.get("ngay", ""),
        ten_danh_muc(giao_dich.get("danh_muc", "")),
        giao_dich.get("mo_ta", ""),
        ten_loai(giao_dich.get("loai", "")),
        giao_dich.get("so_tien", 0),
    ]


def noi_dung_csv(danh_sach_giao_dich):
    """Tạo nội dung CSV (chuỗi) từ danh sách giao dịch.

    Dùng ``utf-8-sig`` khi ghi ra file để Microsoft Excel đọc đúng tiếng Việt.
    Dòng đầu tiên là dòng tiêu đề, sau đó là từng giao dịch.
    """
    from sochitieu.danh_muc import ten_danh_muc, ten_loai

    bo_dem = io.StringIO()
    bo_ghi = csv.writer(bo_dem)
    bo_ghi.writerow(COT_CSV)
    for giao_dich in danh_sach_giao_dich:
        bo_ghi.writerow(_dong_csv(giao_dich, ten_danh_muc, ten_loai))
    return bo_dem.getvalue()


def xuat_csv(duong_dan, danh_sach_giao_dich):
    """Ghi danh sách giao dịch ra file CSV.

    Trả về số dòng dữ liệu đã ghi (không tính dòng tiêu đề), hoặc ``-1`` nếu
    gặp lỗi ghi file.
    """
    try:
        with open(duong_dan, "w", encoding="utf-8-sig", newline="") as tep:
            tep.write(noi_dung_csv(danh_sach_giao_dich))
    except (PermissionError, OSError) as loi:
        print("[Cảnh báo] Không xuất được file CSV:", loi)
        return -1
    return len(danh_sach_giao_dich)
