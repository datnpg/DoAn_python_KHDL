
"""Xuat cac bieu do phan tich cua do an."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .tien_ich import kiem_tra_bang


def ve_bieu_do_cot(df: pd.DataFrame, *, cot_nhom: str, cot_gia_tri: str,
                  tieu_de: str, nhan_y: str, gioi_han_y=None):
    """Ve bieu do cot va tra ve Figure, Axes; khong sua bang dau vao."""
    kiem_tra_bang(df, [cot_nhom, cot_gia_tri])

    gia_tri = pd.to_numeric(df[cot_gia_tri], errors="raise")

    if np.isinf(gia_tri.to_numpy(dtype=float, na_value=np.nan)).any():
        raise ValueError("Gia tri bieu do khong duoc vo han")
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    bars = ax.bar(df[cot_nhom].astype(str), gia_tri.to_numpy(dtype=float, na_value=np.nan),
                  color="#367a89")
    ax.bar_label(bars, labels=[f"{v:.2f}" if pd.notna(v) else "N/A" for v in gia_tri],
                 padding=4, fontsize=9)
    ax.set(title=tieu_de, ylabel=nhan_y)
    ax.grid(axis="y", alpha=.2)
    ax.set_axisbelow(True)

    if gioi_han_y is not None:
        ax.set_ylim(*gioi_han_y)
    else:
        ax.margins(y=.17)
    return fig, ax


def ve_so_sanh_ty_le_ksi(df: pd.DataFrame, *, cot_nhom: str = "nhom_tuoi",
                         cot_tho: str = "ty_le_tho",
                         cot_chuan_hoa: str = "ty_le_chuan_hoa"):
    """So sanh ty le KSI tho va chuan hoa tren cung mau bang cot ghep."""
    kiem_tra_bang(df, [cot_nhom, cot_tho, cot_chuan_hoa])

    values = df[[cot_tho, cot_chuan_hoa]].apply(pd.to_numeric, errors="raise")

    if (values.isna().any().any() or not values.ge(0).all().all()
            or not values.le(100).all().all()):
        raise ValueError("Ty le KSI phai nam trong [0, 100] va khong thieu")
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


def luu_bieu_do(fig, duong_dan: str | Path, *, dpi: int = 180) -> Path:
    """Luu Figure ra tep anh, tu tao thu muc neu chua co."""
    path = Path(duong_dan)
    if path.suffix.lower() not in {".png", ".pdf", ".svg"}:
        raise ValueError("Chi ho tro PNG, PDF, SVG")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    return path


def xuat_bieu_do(
    cau_hinh: CauHinh,
    ket_qua_tuoi_xe: dict,
    ket_qua_vi_tri: dict,
    ket_qua_tuoi_nan_nhan: dict,
    bootstrap_tuoi: pd.DataFrame,
) -> None:
    """Xuat 8 bieu do PNG tu cac bang ket qua da tinh."""
    goc = cau_hinh.duong_dan("hinh")
    dpi = cau_hinh.lay("bieu_do.dpi")

    def luu(fig, nhom, ten):
        try:
            luu_bieu_do(
                fig, goc / nhom / f"{ten}.png", dpi=dpi
            )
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

    # 2. Vi tri ngoi
    nhom = "vi_tri_ngoi"

    ty_le = ket_qua_vi_tri["tong_the"]["ty_le_ksi"]
    ss = ket_qua_vi_tri["so_sanh"]

    bang = pd.DataFrame({
        "Ghế trước": [
            ty_le.loc["Ngồi trước"], *ss["ty_le_truoc"]
        ],
        "Ghế sau": [
            ty_le.loc["Ngồi sau"], *ss["ty_le_sau"]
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
        ylim=(0, 100),
    )
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    luu(fig, nhom, "tuoi_nan_nhan_04_khoang_tin_cay_bootstrap")
