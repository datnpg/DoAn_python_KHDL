
"""Xuat cac bieu do phan tich cua do an."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .tien_ich import (
    ve_bieu_do_cot,
    ve_so_sanh_ty_le_ksi,
    luu_bieu_do
)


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
