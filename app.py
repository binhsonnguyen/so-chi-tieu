"""Sổ Chi Tiêu - ứng dụng web quản lý và phân tích chi tiêu cá nhân.

Đây là điểm chạy của chương trình: tạo đối tượng Flask, khai báo các route và
nối chúng với các module trong gói ``sochitieu``.

Chạy chương trình::

    python app.py

Sau đó mở trình duyệt tại địa chỉ http://127.0.0.1:5057

Môn học: Khoa học Dữ liệu - Trường Đại học Thành Đô.
Tác giả: Nguyễn Bình Sơn.
"""

import os
from datetime import date

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from sochitieu import bieu_do, luu_tru, thong_ke
from sochitieu.danh_muc import (
    CAC_LOAI,
    DANH_MUC,
    bieu_tuong_danh_muc,
    mau_danh_muc,
    ten_danh_muc,
    ten_loai,
)
from sochitieu.kiem_tra import LoiDuLieu, lam_sach_chuoi, tao_giao_dich

# Đường dẫn tuyệt đối tới file dữ liệu, tính từ vị trí của chính file app.py
THU_MUC_GOC = os.path.dirname(os.path.abspath(__file__))
DUONG_DAN_DU_LIEU = os.path.join(THU_MUC_GOC, "du_lieu", "chi_tieu.json")

CONG = 5057

app = Flask(__name__)
app.secret_key = "so-chi-tieu-thanh-do-2026"

# Đăng ký các hàm dùng được trực tiếp trong template (Jinja filter)
app.jinja_env.filters["tien"] = thong_ke.dinh_dang_tien
app.jinja_env.filters["ten_dm"] = ten_danh_muc
app.jinja_env.filters["ten_loai"] = ten_loai
app.jinja_env.filters["mau_dm"] = mau_danh_muc
app.jinja_env.filters["bieu_tuong_dm"] = bieu_tuong_danh_muc


@app.context_processor
def bien_dung_chung():
    """Cung cấp các biến dùng chung cho mọi template (danh mục, loại, năm)."""
    return {
        "DANH_MUC": DANH_MUC,
        "CAC_LOAI": CAC_LOAI,
        "nam_hien_tai": date.today().year,
    }


def _lay_du_lieu():
    """Đọc toàn bộ dữ liệu từ file JSON (bọc lại cho gọn khi dùng ở route)."""
    return luu_tru.doc_du_lieu(DUONG_DAN_DU_LIEU)


@app.route("/")
def trang_danh_sach():
    """Trang chủ: danh sách giao dịch kèm bộ lọc danh mục / tháng / từ khoá."""
    du_lieu = _lay_du_lieu()
    tat_ca = du_lieu["giao_dich"]

    # Đọc các tham số lọc từ query string, ví dụ: /?danh_muc=an_uong&thang=2026-06
    danh_muc_loc = lam_sach_chuoi(request.args.get("danh_muc", ""))
    thang_loc = lam_sach_chuoi(request.args.get("thang", ""))
    tu_khoa = lam_sach_chuoi(request.args.get("tu_khoa", ""))

    ket_qua = thong_ke.loc_giao_dich(
        tat_ca,
        danh_muc=danh_muc_loc or None,
        thang=thang_loc or None,
        tu_khoa=tu_khoa or None,
    )
    ket_qua = thong_ke.sap_xep_theo_ngay(ket_qua)

    return render_template(
        "danh_sach.html",
        giao_dich=ket_qua,
        tom_tat=thong_ke.tom_tat(ket_qua),
        cac_thang=thong_ke.danh_sach_thang(tat_ca),
        nhan_thang=thong_ke.nhan_thang,
        danh_muc_loc=danh_muc_loc,
        thang_loc=thang_loc,
        tu_khoa=tu_khoa,
        tong_so=len(tat_ca),
    )


@app.route("/them", methods=["GET", "POST"])
def trang_them_moi():
    """Form thêm giao dịch mới.

    - Phương thức GET : hiện form trống (ngày mặc định là hôm nay).
    - Phương thức POST: kiểm tra dữ liệu. Nếu sai thì hiện lỗi đỏ và giữ lại
      những gì người dùng đã nhập; nếu đúng thì lưu file, flash xanh và chuyển
      về trang danh sách.
    """
    if request.method == "POST":
        du_lieu_tho = {
            "ngay": request.form.get("ngay", ""),
            "loai": request.form.get("loai", ""),
            "danh_muc": request.form.get("danh_muc", ""),
            "mo_ta": request.form.get("mo_ta", ""),
            "so_tien": request.form.get("so_tien", ""),
        }
        try:
            giao_dich_moi = tao_giao_dich(du_lieu_tho)
        except LoiDuLieu as loi:
            # Lỗi nhập liệu: hiện lại form với thông báo và dữ liệu cũ
            return render_template(
                "them_moi.html",
                loi=str(loi),
                gia_tri=du_lieu_tho,
                hom_nay=date.today().isoformat(),
            ), 400

        du_lieu = _lay_du_lieu()
        da_them = luu_tru.them_giao_dich(du_lieu, giao_dich_moi)
        if luu_tru.ghi_du_lieu(DUONG_DAN_DU_LIEU, du_lieu):
            flash(
                "Đã thêm giao dịch %s: %s (%s)."
                % (da_them["ma"], da_them["mo_ta"],
                   thong_ke.dinh_dang_tien(da_them["so_tien"])),
                "thanh_cong",
            )
            return redirect(url_for("trang_danh_sach"))
        # Ghi file thất bại - báo lỗi nhưng không làm sập ứng dụng
        return render_template(
            "them_moi.html",
            loi="Không lưu được dữ liệu xuống file. Vui lòng kiểm tra quyền ghi.",
            gia_tri=du_lieu_tho,
            hom_nay=date.today().isoformat(),
        ), 500

    # Phương thức GET
    return render_template(
        "them_moi.html",
        loi=None,
        gia_tri={"ngay": date.today().isoformat(), "loai": "chi"},
        hom_nay=date.today().isoformat(),
    )


@app.route("/xoa/<ma>", methods=["POST"])
def xoa(ma):
    """Xoá một giao dịch theo mã rồi quay lại trang danh sách."""
    du_lieu = _lay_du_lieu()
    if luu_tru.xoa_giao_dich(du_lieu, ma):
        if luu_tru.ghi_du_lieu(DUONG_DAN_DU_LIEU, du_lieu):
            flash("Đã xoá giao dịch %s." % ma, "thanh_cong")
        else:
            flash("Không lưu được thay đổi xuống file.", "canh_bao")
    else:
        flash("Không tìm thấy giao dịch có mã '%s'." % ma, "canh_bao")
    return redirect(url_for("trang_danh_sach"))


@app.route("/thong-ke")
def trang_thong_ke():
    """Trang thống kê: các số liệu tổng hợp và hai biểu đồ SVG."""
    du_lieu = _lay_du_lieu()
    tat_ca = du_lieu["giao_dich"]

    theo_danh_muc = thong_ke.chi_theo_danh_muc(tat_ca)
    theo_thang = thong_ke.chi_theo_thang(tat_ca)

    # Gán màu xanh mực cho biểu đồ cột dọc theo tháng
    muc_thang = []
    for muc in theo_thang:
        ban_sao = dict(muc)
        ban_sao["mau"] = bieu_do.MAU_MUC
        muc_thang.append(ban_sao)

    return render_template(
        "thong_ke.html",
        tom_tat=thong_ke.tom_tat(tat_ca),
        theo_danh_muc=theo_danh_muc,
        theo_thang=theo_thang,
        lon_nhat=thong_ke.giao_dich_lon_nhat(tat_ca, "chi"),
        nho_nhat=thong_ke.giao_dich_nho_nhat(tat_ca, "chi"),
        svg_danh_muc=bieu_do.bieu_do_cot_ngang(theo_danh_muc),
        svg_thang=bieu_do.bieu_do_cot_doc(muc_thang),
    )


@app.route("/xuat-csv")
def xuat_csv():
    """Tải toàn bộ giao dịch dưới dạng file CSV mở được bằng Excel."""
    du_lieu = _lay_du_lieu()
    danh_sach = thong_ke.sap_xep_theo_ngay(du_lieu["giao_dich"], giam_dan=False)
    noi_dung = luu_tru.noi_dung_csv(danh_sach)
    # BOM utf-8-sig giúp Excel nhận đúng bảng mã tiếng Việt
    du_lieu_tra_ve = noi_dung.encode("utf-8-sig")
    ten_tep = "so_chi_tieu_%s.csv" % date.today().isoformat()
    return Response(
        du_lieu_tra_ve,
        content_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="%s"' % ten_tep},
    )


@app.errorhandler(404)
def loi_khong_tim_thay(loi):
    """Xử lý lỗi 404: hiện trang thông báo tiếng Việt thân thiện."""
    return render_template("loi_404.html", duong_dan=request.path), 404


if __name__ == "__main__":
    print("Sổ Chi Tiêu đang chạy tại http://127.0.0.1:%d" % CONG)
    app.run(host="127.0.0.1", port=CONG, debug=False)
