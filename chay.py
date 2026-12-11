import pandas as pd
from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.nap import BoNapDuLieu
from src.tai_nan_giao_thong.lam_sach import lam_sach
from src.tai_nan_giao_thong.lop_co_so import DuLieuError

from src.tai_nan_giao_thong.lam_sach_collisions import (
    chon_thuoc_tinh_collisions
)

from src.tai_nan_giao_thong.lam_sach_vehicles import (
    chon_thuoc_tinh_vehicle
)

from src.tai_nan_giao_thong.lam_sach_casualties import (
    BoLamSachCasualty
)

from src.tai_nan_giao_thong.ghep_bang import (
    ghep_ba_bang,
    tao_bao_cao_chat_luong,
    xuat_bang_va_bao_cao
)

from src.tai_nan_giao_thong.nap import luu_csv

from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
    phan_tich_tuoi_phuong_tien
)

from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import (
    phan_tich_vi_tri_ngoi
)

from src.tai_nan_giao_thong.phan_tich_do_tuoi import (
    PhanTichDoTuoi
)

from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import (
    bootstrap_vi_tri_ngoi
)

def main() -> None:
    """Chay quy trinh xu ly du lieu cua do an."""

    # 1. Khoi tao cau hinh
    cau_hinh = CauHinh()
    bo_nap = BoNapDuLieu(cau_hinh)

    # 2. Nap ba bang du lieu
    df_collisions = bo_nap.nap_bang(
        cau_hinh.duong_dan("collisions"),
        "collisions"
    )

    df_vehicles = bo_nap.nap_bang(
        cau_hinh.duong_dan("vehicles"),
        "vehicles"
    )

    df_casualties = bo_nap.nap_bang(
        cau_hinh.duong_dan("casualties"),
        "casualties"
    )

    print("Kich thuoc truoc khi lam sach:")
    print("Collisions:", df_collisions.shape)
    print("Vehicles:", df_vehicles.shape)
    print("Casualties:", df_casualties.shape)

    # 3. Lam sach ba bang du lieu
    df_collisions_clean = lam_sach(
        df_collisions, cau_hinh=cau_hinh
    )

    df_vehicles_clean = lam_sach(
        df_vehicles, cau_hinh=cau_hinh
    )

    df_casualties_clean = lam_sach(
        df_casualties, cau_hinh=cau_hinh
    )

    print("\nKich thuoc sau khi lam sach:")
    print("Collisions:", df_collisions_clean.shape)
    print("Vehicles:", df_vehicles_clean.shape)
    print("Casualties:", df_casualties_clean.shape)

    # 4. Chon thuoc tinh phuc vu nghien cuu
    df_col = chon_thuoc_tinh_collisions(
        df_collisions_clean,
        cau_hinh=cau_hinh
    )

    df_veh = chon_thuoc_tinh_vehicle(
        df_vehicles_clean,
        cau_hinh=cau_hinh
    )

    df_cas = BoLamSachCasualty(
        cau_hinh
    ).chon_thuoc_tinh(df_casualties_clean)

    print("\nKich thuoc sau khi chon thuoc tinh:")
    print("Collisions:", df_col.shape)
    print("Vehicles:", df_veh.shape)
    print("Casualties:", df_cas.shape)

    # 5. Ghep ba bang du lieu
    df_hop_nhat = ghep_ba_bang(
        df_casualties=df_cas,
        df_vehicles=df_veh,
        df_collisions=df_col,
        how="left",
        strict_keys=True
    )

    print("\nKich thuoc bang sau ghep:")
    print(df_hop_nhat.shape)

    # 6. Tao bao cao chat luong
    bao_cao = tao_bao_cao_chat_luong(
        df_casualties=df_cas,
        df_vehicles=df_veh,
        df_collisions=df_col,
        df_hop_nhat=df_hop_nhat
    )

    # 7. Xuat bang gop va bao cao
    tep_csv, tep_json = xuat_bang_va_bao_cao(
        df_hop_nhat=df_hop_nhat,
        bao_cao=bao_cao,
        duong_dan_csv=cau_hinh.duong_dan("bang_gop"),
        duong_dan_json=cau_hinh.duong_dan("bao_cao_chat_luong")
    )

    print("\nDa xuat bang gop:", tep_csv)
    print("Da xuat bao cao:", tep_json)


    # 8. Doc cau hinh phan tich
    so_mau_toi_thieu = cau_hinh.lay(
        "phan_tich.so_mau_toi_thieu"
    )

    csv_cfg = cau_hinh.lay("csv")

    # 9. Phan tich tuoi phuong tien
    ket_qua_tuoi_xe = phan_tich_tuoi_phuong_tien(
        df_hop_nhat,
        so_mau_toi_thieu=so_mau_toi_thieu
    )

    print("\nKet qua phan tich tuoi phuong tien:")
    print(ket_qua_tuoi_xe["so_sanh"])

    # 10. Phan tich vi tri ngoi
    ket_qua_vi_tri = phan_tich_vi_tri_ngoi(
        df_hop_nhat,
        so_mau_toi_thieu=so_mau_toi_thieu
    )

    print("\nKet qua phan tich vi tri ngoi:")
    print(ket_qua_vi_tri["so_sanh"])

    # 11. Phan tich tuoi nan nhan
    bo_phan_tich_tuoi = PhanTichDoTuoi(cau_hinh)

    ket_qua_tuoi_nan_nhan = bo_phan_tich_tuoi.phan_tich(
        df_hop_nhat
    )

    print("\nKet qua phan tich tuoi nan nhan:")
    print(ket_qua_tuoi_nan_nhan["bang_ket_qua_chinh"])


    # 12. Xuat ket qua phan tich tuoi phuong tien
    thu_muc_tuoi_xe = (
        cau_hinh.duong_dan("bang") / "tuoi_phuong_tien"
    )

    for ten in [
        "tong_the",
        "so_sanh",
        "phan_tang",
        "chat_luong"
    ]:
        luu_csv(
            ket_qua_tuoi_xe[ten],
            thu_muc_tuoi_xe / f"tuoi_phuong_tien_{ten}.csv",
            ghi_de=True,
            **csv_cfg
        )

    # 13. Xuat ket qua phan tich vi tri ngoi
    thu_muc_vi_tri = (
        cau_hinh.duong_dan("bang") / "vi_tri_ngoi"
    )

    chat_luong_vi_tri = pd.DataFrame({
        "buoc": [
            "Bảng ghép",
            "Hành khách hợp lệ",
            "Đủ thông tin bối cảnh",
            "Thuộc tầng đủ mẫu"
        ],
        "so_nan_nhan": [
            len(df_hop_nhat),
            ket_qua_vi_tri["so_nan_nhan_eligible"],
            ket_qua_vi_tri["so_nan_nhan_du_boi_canh"],
            ket_qua_vi_tri["so_nan_nhan_mau_chung"]
        ]
    })

    cac_bang_vi_tri = {
        "tong_the": ket_qua_vi_tri["tong_the"]
            .rename_axis("vi_tri").reset_index(),
        "so_sanh": ket_qua_vi_tri["so_sanh"],
        "phan_tang": ket_qua_vi_tri["phan_tang"],
        "chat_luong": chat_luong_vi_tri
    }

    for ten, bang in cac_bang_vi_tri.items():
        luu_csv(
            bang,
            thu_muc_vi_tri / f"vi_tri_ngoi_{ten}.csv",
            ghi_de=True,
            **csv_cfg
        )

    # 14. Xuat ket qua phan tich tuoi nan nhan
    thu_muc_tuoi_nan_nhan = (
        cau_hinh.duong_dan("bang") / "tuoi_nan_nhan"
    )

    cac_bang_tuoi_nan_nhan = [
        "bang_11_nhom",
        "bang_5_nhom",
        "bang_ket_qua_chinh",
        "bang_trong_so_chinh",
        "bang_n",
        "bang_ksi"
    ]

    for ten in cac_bang_tuoi_nan_nhan:
        bang = ket_qua_tuoi_nan_nhan[ten]

        if ten in [
            "bang_11_nhom",
            "bang_5_nhom",
            "bang_ket_qua_chinh"
        ]:
            bang = bang.rename_axis("nhom_tuoi")

        luu_csv(
            bang.reset_index(),
            thu_muc_tuoi_nan_nhan / f"tuoi_nan_nhan_{ten}.csv",
            ghi_de=True,
            **csv_cfg
        )

    print("\nDa phan tich thanh cong ca ba huong.")
    print("Da xuat 14 bang thong ke chinh.")


    # 15. Phan tich do nhay tuoi phuong tien
    nguong_do_nhay = cau_hinh.lay(
        "phan_tich.nguong_do_nhay"
    )

    ds_tuoi_xe = []

    for n in nguong_do_nhay:
        try:
            kq = (
                ket_qua_tuoi_xe
                if n == so_mau_toi_thieu
                else phan_tich_tuoi_phuong_tien(df_hop_nhat, n)
            )
        except DuLieuError as loi:
            if "Khong co tang du mau" not in str(loi):
                raise

            for nhom in ket_qua_tuoi_xe["so_sanh"]["nhom_tuoi"]:
                ds_tuoi_xe.append({
                    "nguong": n,
                    "so_tang": 0,
                    "n_mau_chung": 0,
                    "nhom_tuoi": nhom,
                    "ty_le_chuan_hoa": pd.NA,
                    "chenh_lech_so_voi_0_5": pd.NA
                })
            continue

        for _, dong in kq["so_sanh"].iterrows():
            ds_tuoi_xe.append({
                "nguong": n,
                "so_tang": kq["so_tang_du_mau"],
                "n_mau_chung": kq["so_nan_nhan_mau_chung"],
                "nhom_tuoi": dong["nhom_tuoi"],
                "ty_le_chuan_hoa": dong["ty_le_chuan_hoa"],
                "chenh_lech_so_voi_0_5":
                    dong["chenh_lech_ty_le_chuan_hoa"]
            })

    do_nhay_tuoi_xe = pd.DataFrame(ds_tuoi_xe)

    luu_csv(
        do_nhay_tuoi_xe,
        thu_muc_tuoi_xe / "tuoi_phuong_tien_do_nhay.csv",
        ghi_de=True,
        **csv_cfg
    )

    # 16. Phan tich do nhay vi tri ngoi
    ds_vi_tri = []

    for n in nguong_do_nhay:
        try:
            kq = (
                ket_qua_vi_tri
                if n == so_mau_toi_thieu
                else phan_tich_vi_tri_ngoi(df_hop_nhat, n)
            )

        except DuLieuError as loi:
            if "Khong co tang du so mau" not in str(loi):
                raise

            ds_vi_tri.append({
                "nguong": n,
                "so_tang": 0,
                "so_nan_nhan": 0,
                "chenh_tho": pd.NA,
                "chenh_chuan_hoa": pd.NA
            })
            continue

        delta = kq["so_sanh"]["chenh_lech_diem_phan_tram"]

        ds_vi_tri.append({
            "nguong": n,
            "so_tang": len(kq["phan_tang"]),
            "so_nan_nhan": kq["so_nan_nhan_mau_chung"],
            "chenh_tho": delta.iloc[0],
            "chenh_chuan_hoa": delta.iloc[1]
        })

    do_nhay_vi_tri = pd.DataFrame(ds_vi_tri)

    luu_csv(
        do_nhay_vi_tri,
        thu_muc_vi_tri / "vi_tri_ngoi_do_nhay.csv",
        ghi_de=True,
        **csv_cfg
    )

    # 17. Xuat phan tich do nhay tuoi nan nhan
    for ten in [
        "bang_nhay_cam_tong_quan",
        "bang_nhay_cam_theo_tuoi"
    ]:
        luu_csv(
            ket_qua_tuoi_nan_nhan[ten],
            thu_muc_tuoi_nan_nhan / f"tuoi_nan_nhan_{ten}.csv",
            ghi_de=True,
            **csv_cfg
        )

    print("\nDa hoan thanh phan tich do nhay.")
    print("Da xuat them 4 bang thong ke.")

    # 18. Cluster Bootstrap vi tri ngoi
    print("\nDang thuc hien Bootstrap vi tri ngoi...")

    bootstrap_vi_tri = bootstrap_vi_tri_ngoi(
        df_hop_nhat,
        ket_qua_vi_tri,
        so_lan=cau_hinh.lay(
            "phan_tich.vi_tri_ngoi.so_lan_bootstrap"
        ),
        random_state=cau_hinh.lay("seed")
    )

    luu_csv(
        bootstrap_vi_tri,
        thu_muc_vi_tri / "vi_tri_ngoi_bootstrap.csv",
        ghi_de=True,
        **csv_cfg
    )

    print(bootstrap_vi_tri)

    # 19. Cluster Bootstrap tuoi nan nhan
    print("\nDang thuc hien Bootstrap tuoi nan nhan...")

    bootstrap_tuoi, so_lan_hop_le = (
        bo_phan_tich_tuoi.bootstrap(
            ket_qua_tuoi_nan_nhan
        )
    )

    luu_csv(
        bootstrap_tuoi.rename_axis("nhom_tuoi").reset_index(),
        thu_muc_tuoi_nan_nhan / "tuoi_nan_nhan_bang_bootstrap.csv",
        ghi_de=True,
        **csv_cfg
    )

    print(bootstrap_tuoi)
    print("So lan Bootstrap tuoi nan nhan hop le:", so_lan_hop_le)

    print("\nDa hoan thanh Cluster Bootstrap.")
    print("Da xuat them 2 bang thong ke.")


if __name__ == "__main__":
    main()
