
"""Xuat cac bieu do phan tich cua do an."""

from pathlib import Path

from matplotlib.axes import Axes
from matplotlib.figure import Figure
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .phan_tich import BoPhanTich
from .phan_tich_tuoi_phuong_tien import bootstrap_tuoi_phuong_tien
from .phan_tich_do_tuoi_nan_nhan import PhanTichDoTuoi
from .tien_ich import kiem_tra_bang


def _gia_tri_so(cot: pd.Series) -> pd.Series:
    try:
        return pd.to_numeric(cot, errors="raise")
    except (TypeError, ValueError) as loi:
        raise DuLieuError(f"Gia tri khong phai so trong cot {cot.name}: {loi}") from loi


def ve_bieu_do_cot(
    df: pd.DataFrame, *, cot_nhom: str, cot_gia_tri: str,
    tieu_de: str, nhan_y: str, gioi_han_y: tuple[float | None, float | None] | None = None,
) -> tuple[Figure, Axes]:
    """Ve bieu do cot, giu nguyen du lieu dau vao.

    Tham so:
        df, cot_nhom, cot_gia_tri: Bang, cot nhan nhom va cot chieu cao.
        tieu_de, nhan_y, gioi_han_y: Tieu de, nhan va hai can truc tung.
    Tra ve:
        Figure va Axes cua bieu do.
    Ngoai le:
        DuLieuError: Khi bang, cot, gia tri hoac gioi han truc khong hop le.
    """
    import matplotlib.pyplot as plt

    kiem_tra_bang(df, [cot_nhom, cot_gia_tri])

    gia_tri = _gia_tri_so(df[cot_gia_tri])

    if np.isinf(gia_tri.to_numpy(dtype=float, na_value=np.nan)).any():
        raise DuLieuError(f"Gia tri cot {cot_gia_tri} khong duoc vo han")
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    bars = ax.bar(df[cot_nhom].astype(str), gia_tri.to_numpy(dtype=float, na_value=np.nan),
                  color="#367a89")
    ax.bar_label(bars, labels=[f"{v:.2f}" if pd.notna(v) else "N/A" for v in gia_tri],
                 padding=4, fontsize=9)
    ax.set(title=tieu_de, ylabel=nhan_y)
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)

    if gioi_han_y is not None:
        try:
            ax.set_ylim(*gioi_han_y)
        except (TypeError, ValueError) as loi:
            plt.close(fig)
            raise DuLieuError(f"gioi_han_y khong hop le: {gioi_han_y}") from loi
    else:
        ax.margins(y=.17)
    return fig, ax


def ve_so_sanh_ty_le_ksi(df: pd.DataFrame, *, cot_nhom: str = "nhom_tuoi",
                         cot_tho: str = "ty_le_tho",
                         cot_chuan_hoa: str = "ty_le_chuan_hoa") -> tuple[Figure, Axes]:
    """So sanh ty le KSI tho va chuan hoa tren cung mau bang cot ghep.

    Tham so:
        df, cot_nhom: Bang va cot nhan nhom.
        cot_tho, cot_chuan_hoa: Hai cot chua ty le phan tram.
    Tra ve:
        Figure va Axes cua bieu do.
    Ngoai le:
        DuLieuError: Khi bang hoac cot khong hop le, ty le thieu hoac ngoai [0, 100].
    """
    import matplotlib.pyplot as plt

    kiem_tra_bang(df, [cot_nhom, cot_tho, cot_chuan_hoa])

    values = df[[cot_tho, cot_chuan_hoa]].apply(_gia_tri_so)

    cot_sai = values.isna().any() | ~values.ge(0).all() | ~values.le(100).all()
    if cot_sai.any():
        raise DuLieuError(f"Ty le KSI cot {list(values.columns[cot_sai])} "
                          "phai nam trong [0, 100] va khong thieu")
    x = np.arange(len(df))
    fig, ax = plt.subplots(figsize=(8.5, 4.8), layout="constrained")

    for vi_tri, cot, nhan, mau in [(-.19, cot_tho, "Thô (mẫu chung)", "#758b99"),
                                  (.19, cot_chuan_hoa, "Chuẩn hóa theo tầng", "#157a72")]:
        bars = ax.bar(x + vi_tri, values[cot], .36, label=nhan, color=mau)
        ax.bar_label(bars, fmt="%.2f%%", padding=4, fontsize=9)
    ax.set_xticks(x, df[cot_nhom].astype(str))
    ax.set(title="Tỷ lệ KSI trước và sau chuẩn hóa", ylabel="Tỷ lệ KSI (%)",
           ylim=(0, min(115, max(5, float(values.max().max()) * 1.35))))
    ax.legend(loc="upper right")
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)
    return fig, ax


def luu_bieu_do(fig: Figure, duong_dan: str | Path, *, dpi: int = 180) -> Path:
    """Luu Figure ra tep anh, tu tao thu muc neu chua co.

    Tham so:
        fig, duong_dan, dpi: Bieu do, tep dich va do phan giai.
    Tra ve:
        Duong dan tep da ghi.
    Ngoai le:
        DuLieuError: Khi dinh dang, duong dan hoac tham so xuat anh khong hop le.
    """
    path = Path(duong_dan)
    if path.suffix.lower() not in {".png", ".pdf", ".svg"}:
        raise DuLieuError(f"Chi ho tro PNG, PDF, SVG: {path}")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=dpi, bbox_inches="tight")
    except (OSError, TypeError, ValueError) as loi:
        raise DuLieuError(f"Khong ghi duoc bieu do {path} (dpi={dpi}): {loi}") from loi
    return path


def ve_bootstrap_tuoi_phuong_tien(bang: pd.DataFrame) -> tuple[Figure, Axes]:
    """Ve uoc luong diem va khoang tin cay percentile 95% theo nhom tuoi xe."""
    import matplotlib.pyplot as plt

    cot = ["ty_le_ksi_chuan_hoa_pct", "ci_95_duoi_pct", "ci_95_tren_pct"]
    kiem_tra_bang(bang, ["nhom_tuoi", *cot])
    gia_tri = bang[cot].apply(_gia_tri_so)
    if (not np.isfinite(gia_tri.to_numpy(dtype=float)).all()
            or (gia_tri < 0).any().any() or (gia_tri > 100).any().any()
            or (gia_tri[cot[1]] > gia_tri[cot[2]]).any()):
        raise DuLieuError("Khoang tin cay Bootstrap tuoi xe khong hop le")
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    x = np.arange(len(bang))
    duoi, tren = gia_tri[cot[1]], gia_tri[cot[2]]
    ax.vlines(x, duoi, tren, color="#157a72", linewidth=2, label="Khoảng tin cậy 95%")
    ax.hlines(duoi, x - .07, x + .07, color="#157a72")
    ax.hlines(tren, x - .07, x + .07, color="#157a72")
    ax.scatter(x, gia_tri[cot[0]], color="#164e63", zorder=3, label="KSI chuẩn hóa")
    ax.set_xticks(x, bang["nhom_tuoi"].astype(str))
    ax.set(title="KSI chuẩn hóa theo tuổi xe và khoảng tin cậy 95%",
           xlabel="Tuổi phương tiện (năm)", ylabel="Tỷ lệ KSI (%)",
           ylim=(0, min(105, max(5, float(gia_tri.max().max()) * 1.3))))
    ax.grid(axis="y", alpha=.25)
    ax.legend()
    return fig, ax


def xuat_bieu_do(
    cau_hinh: CauHinh,
    ket_qua_tuoi_xe: dict,
    ket_qua_vi_tri: dict,
    ket_qua_tuoi_nan_nhan: dict,
    bootstrap_tuoi: pd.DataFrame,
    *, thu_muc_ra: str | Path | None = None,
) -> list[Path]:
    """Xuat 9 bieu do PNG tu cac bang ket qua da tinh."""
    import matplotlib.pyplot as plt

    goc = cau_hinh.duong_dan("hinh") if thu_muc_ra is None else Path(thu_muc_ra)
    cac_tep: list[Path] = []
    dpi = cau_hinh.lay("bieu_do.dpi")

    def luu(fig, nhom, ten):
        try:
            tep = goc / nhom / f"{ten}.png"
            if not tep.resolve().is_relative_to(goc.resolve()):
                raise DuLieuError(f"Duong dan anh nam ngoai thu muc ra: {tep}")
            cac_tep.append(luu_bieu_do(fig, tep, dpi=dpi))
        finally:
            plt.close(fig)

    # 1. Tuoi phuong tien
    nhom = "tuoi_phuong_tien"

    fig, ax = ve_bieu_do_cot(
        ket_qua_tuoi_xe["tong_the"],
        cot_nhom="nhom_tuoi",
        cot_gia_tri="ty_le_ksi",
        tieu_de="Tỷ lệ KSI theo tuổi phương tiện — tổng thể",
        nhan_y="Tỷ lệ KSI (%)",
    )
    ax.set_xlabel("Tuổi phương tiện (năm)")
    luu(fig, nhom, "tuoi_phuong_tien_01_ksi_tong_the")

    fig, ax = ve_so_sanh_ty_le_ksi(
        ket_qua_tuoi_xe["so_sanh"]
    )
    ax.set_xlabel("Tuổi phương tiện (năm)")
    luu(fig, nhom, "tuoi_phuong_tien_02_ksi_tho_chuan_hoa")

    fig, ax = ve_bieu_do_cot(
        ket_qua_tuoi_xe["chat_luong"],
        cot_nhom="trang_thai_tuoi",
        cot_gia_tri="ty_le_ksi",
        tieu_de="So sánh KSI theo tình trạng có/thiếu tuổi xe",
        nhan_y="Tỷ lệ KSI (%)",
    )
    luu(fig, nhom, "tuoi_phuong_tien_03_ksi_theo_tinh_trang_tuoi")

    fig, ax = ve_bootstrap_tuoi_phuong_tien(ket_qua_tuoi_xe["bootstrap"])
    luu(fig, nhom, "tuoi_phuong_tien_04_khoang_tin_cay_bootstrap")

    # 2. Vi tri ngoi
    nhom = "vi_tri_ngoi"

    ghe = cau_hinh.lay("phan_tich.vi_tri_ngoi.ma_vi_tri")
    ty_le = ket_qua_vi_tri["tong_the"]["ty_le_ksi"]
    ss = ket_qua_vi_tri["so_sanh"]

    bang = pd.DataFrame({
        ghe[1]: [
            ty_le.loc[ghe[1]], *ss["ty_le_truoc"]
        ],
        ghe[2]: [
            ty_le.loc[ghe[2]], *ss["ty_le_sau"]
        ],
    }, index=[
        "Toàn mẫu hợp lệ",
        "Thô trên mẫu chung",
        "Chuẩn hóa trên mẫu chung"
    ])

    ax = bang.plot.bar(
        rot=0, figsize=(9, 4),
        color=["#24587a", "#bf6232"]
    )
    ax.set(
        title="Tỷ lệ KSI theo vị trí ngồi",
        ylabel="Nạn nhân KSI (%)"
    )
    fig = ax.figure
    fig.tight_layout()
    luu(fig, nhom, "vi_tri_ngoi_ty_le_ksi")

    # 3. Tuoi nan nhan
    nhom = "tuoi_nan_nhan"
    kq = ket_qua_tuoi_nan_nhan

    fig, ax = ve_bieu_do_cot(
        kq["bang_5_nhom"].rename_axis("nhom_tuoi").reset_index(),
        cot_nhom="nhom_tuoi",
        cot_gia_tri="ty_le_ksi_pct",
        tieu_de="Tỷ lệ KSI theo 5 nhóm tuổi",
        nhan_y="Tỷ lệ KSI (%)",
        gioi_han_y=(0, 100),
    )
    ax.set_xlabel("Nhóm tuổi nạn nhân")
    luu(fig, nhom, "tuoi_nan_nhan_01_ksi_theo_5_nhom_tuoi")

    bang = kq["bang_ket_qua_chinh"].rename_axis(
        "nhom_tuoi"
    ).reset_index()

    fig, ax = ve_so_sanh_ty_le_ksi(
        bang,
        cot_tho="ty_le_ksi_tho_cung_mau_pct",
        cot_chuan_hoa="ty_le_ksi_chuan_hoa_pct",
    )
    ax.set_xlabel("Nhóm tuổi nạn nhân")
    luu(fig, nhom, "tuoi_nan_nhan_02_ksi_tho_va_chuan_hoa")

    bang = kq["bang_nhay_cam_tong_quan"]
    fig, ax = plt.subplots(
        figsize=(8, 4.5), layout="constrained"
    )
    ax.plot(
        bang["nguong_n"],
        bang["ty_le_giu_mau_pct"],
        marker="o"
    )
    ax.set(
        title="Tỷ lệ mẫu được giữ theo ngưỡng cỡ mẫu",
        xlabel="Ngưỡng n tối thiểu ở mỗi nhóm trong mỗi tầng",
        ylabel="Tỷ lệ giữ lại trên mẫu đủ điều kiện (%)",
    )
    ax.grid(axis="y", alpha=0.25)
    luu(fig, nhom, "tuoi_nan_nhan_03_do_nhay_theo_nguong")

    bang = bootstrap_tuoi
    x = np.arange(len(bang))

    fig, ax = plt.subplots(
        figsize=(8, 4.8), layout="constrained"
    )

    duoi = bang["ci_95_duoi_pct"]
    tren = bang["ci_95_tren_pct"]

    ax.vlines(x, duoi, tren, linewidth=2)
    ax.hlines(duoi, x - 0.06, x + 0.06, linewidth=1)
    ax.hlines(tren, x - 0.06, x + 0.06, linewidth=1)

    ax.scatter(
        x,
        bang["ty_le_ksi_chuan_hoa_pct"],
        zorder=3,
        label="Ước lượng chuẩn hóa"
    )

    ax.set_xticks(x, bang.index.astype(str))
    ax.set(
        title="Tỷ lệ KSI chuẩn hóa và khoảng tin cậy Bootstrap 95%",
        xlabel="Nhóm tuổi nạn nhân",
        ylabel="Tỷ lệ KSI (%)",
    )
    ax.margins(y=0.15)
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    luu(fig, nhom, "tuoi_nan_nhan_04_khoang_tin_cay_bootstrap")


    return cac_tep


class BoVeBieuDo:
    """Ve bieu do cua ba huong phan tich tu bang gop da lam sach."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Nhan cau hinh su dung cho phan tich va ve bieu do.

        Tham so:
            cau_hinh: Cau hinh do an.

        Tra ve:
            None.

        Ngoai le:
            Khong chu dong phat sinh ngoai le.
        """
        self._cau_hinh = cau_hinh

    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Phan tich va xuat cac bieu do vao thu muc chi dinh.

        Tham so:
            df: Bang gop nan nhan da lam sach.
            thu_muc_ra: Thu muc nhan cac tep PNG.

        Tra ve:
            Danh sach duong dan cac tep PNG vua xuat.

        Ngoai le:
            DuLieuError: Khi du lieu, cau hinh hoac thu muc ra khong hop le.
        """
        try:
            goc = Path(thu_muc_ra)
            if goc.exists() and not goc.is_dir():
                raise DuLieuError(f"Khong phai thu muc ra: {goc}")
            tuoi_xe, vi_tri, tuoi = BoPhanTich(self._cau_hinh).phan_tich_ba_huong(df)
            tuoi_xe["bootstrap"] = bootstrap_tuoi_phuong_tien(
                df, tuoi_xe, cau_hinh=self._cau_hinh
            )
            bootstrap, _ = PhanTichDoTuoi(self._cau_hinh).bootstrap(tuoi)
            return xuat_bieu_do(
                self._cau_hinh, tuoi_xe, vi_tri, tuoi, bootstrap, thu_muc_ra=goc
            )
        except (OSError, TypeError, ValueError) as loi:
            raise DuLieuError(f"Khong ve duoc bieu do: {loi}") from loi


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do KSI tu bang gop da lam sach.

    Tham so:
        df: Bang gop nan nhan da lam sach.
        thu_muc_ra: Thu muc duy nhat duoc phep ghi anh.

    Tra ve:
        Danh sach duong dan Path cua cac tep PNG vua tao.

    Ngoai le:
        DuLieuError: Khi du lieu, cau hinh hoac duong dan khong hop le.
    """
    return BoVeBieuDo(CauHinh()).ve(df, thu_muc_ra)
