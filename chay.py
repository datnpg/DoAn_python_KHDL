import pandas as pd
import matplotlib
matplotlib.use("Agg") #chương trình xuất ảnh mà không bật cửa sổ biểu đồ.
import json
import logging
import time

from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.nap import BoNapDuLieu
from src.tai_nan_giao_thong.lam_sach import BoLamSachTuDong
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.thong_ke_lam_sach import ThongKeLamSach
from src.tai_nan_giao_thong.bieu_do import xuat_bieu_do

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

from src.tai_nan_giao_thong.phan_tich_do_tuoi_nan_nhan import (
    PhanTichDoTuoi
)

from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import (
    bootstrap_vi_tri_ngoi
)

def main() -> None:
    """Chay quy trinh xu ly du lieu cua do an."""

    # 1. Khoi tao cau hinh
    cau_hinh = CauHinh()
    # Khoi tao nhat ky
    tep_log = cau_hinh.duong_dan("nhat_ky")
    tep_log.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=tep_log,
        filemode="a",
        encoding="utf-8",
        level=cau_hinh.lay("nhat_ky.muc"),
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    bat_dau = time.perf_counter()
    logging.info("Bat dau chay quy trinh")

    bo_nap = BoNapDuLieu(cau_hinh)
    bo_lam_sach = BoLamSachTuDong(cau_hinh)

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

    logging.info("Nap du lieu thanh cong")

    # 3. Lam sach ba bang du lieu
    df_collisions_clean = bo_lam_sach.lam_sach(df_collisions)
    df_vehicles_clean = bo_lam_sach.lam_sach(df_vehicles)
    df_casualties_clean = bo_lam_sach.lam_sach(df_casualties)

    print("\nKich thuoc sau khi lam sach:")
    print("Collisions:", df_collisions_clean.shape)
    print("Vehicles:", df_vehicles_clean.shape)
    print("Casualties:", df_casualties_clean.shape)

    # Dem so dong bi loai va ghi nhat ky rieng tung bang.
    for ten, truoc, sau in [
        ("Collisions", df_collisions, df_collisions_clean),
        ("Vehicles", df_vehicles, df_vehicles_clean),
        ("Casualties", df_casualties, df_casualties_clean),
    ]:
        logging.info(
            "%s: so_dong_truoc=%d so_dong_sau=%d so_dong_bi_loai=%d",
            ten, len(truoc), len(sau), len(truoc) - len(sau)
        )

    # Thong ke thay doi truoc va sau khi lam sach
    thong_ke = pd.DataFrame([
        {
            "bang": "Collisions",
            **ThongKeLamSach(cau_hinh, "collisions").dem(
                df_collisions, df_collisions_clean
            )
        },
        {
            "bang": "Vehicles",
            **ThongKeLamSach(cau_hinh, "vehicles").dem(
                df_vehicles, df_vehicles_clean
            )
        },
        {
            "bang": "Casualties",
            **ThongKeLamSach(cau_hinh, "casualties").dem(
                df_casualties, df_casualties_clean
            )
        }
    ])

    print("\nThong ke lam sach:")
    print(thong_ke)

    luu_csv(
        thong_ke,
        cau_hinh.duong_dan("bang") / "thong_ke_lam_sach.csv",
        ghi_de=True,
        **cau_hinh.lay("csv")
    )
    logging.info("Lam sach du lieu thanh cong")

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

    "logging.info(""Chon thuoc tinh thanh cong"")"

    # Xuat ba bang sach sau khi chon thuoc tinh
    for bang, ten in [
        (df_col, "collisions_sach"),
        (df_veh, "vehicles_sach"),
        (df_cas, "casualties_sach")
    ]:
        luu_csv(
            bang,
            cau_hinh.duong_dan(ten),
            ghi_de=True,
            **cau_hinh.lay("csv")
        )

    logging.info("Da xuat ba bang du lieu trung gian")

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
    logging.info("Ghep bang thanh cong: %s", df_hop_nhat.shape)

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
    "logging.info(""Da xuat 14 bang thong ke chinh"")"

    # Xuat bao cao mau phan tich tuoi nan nhan
    n_ban_dau = len(df_hop_nhat)

    n_du_dieu_kien = len(
        ket_qua_tuoi_nan_nhan["df_mau"]
    )

    n_du_boi_canh = int(
        ket_qua_tuoi_nan_nhan["bang_n"].to_numpy().sum()
    )

    n_mau_chung = ket_qua_tuoi_nan_nhan["so_nan_nhan_giu"]

    bao_cao_mau = pd.DataFrame({
        "giai_doan": [
            "Bảng ghép ban đầu",
            "Mẫu đủ điều kiện",
            "Có đủ thông tin bối cảnh",
            "Mẫu chung sau phân tầng"
        ],
        "so_nan_nhan": [
            n_ban_dau,
            n_du_dieu_kien,
            n_du_boi_canh,
            n_mau_chung
        ],
        "so_bi_loai_o_buoc": [
            0,
            n_ban_dau - n_du_dieu_kien,
            n_du_dieu_kien - n_du_boi_canh,
            n_du_boi_canh - n_mau_chung
        ]
    })

    bao_cao_mau["ty_le_tren_mau_du_dieu_kien_pct"] = (
        100 * bao_cao_mau["so_nan_nhan"] / n_du_dieu_kien
    )

    luu_csv(
        bao_cao_mau,
        thu_muc_tuoi_nan_nhan / "tuoi_nan_nhan_bao_cao_mau.csv",
        ghi_de=True,
        **csv_cfg
    )

    logging.info("Da xuat bao cao mau tuoi nan nhan")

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
    logging.info("Hoan thanh phan tich do nhay")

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
    logging.info("Hoan thanh Cluster Bootstrap")

    # 20. Xuat bieu do tu dong
    xuat_bieu_do(
        cau_hinh=cau_hinh,
        ket_qua_tuoi_xe=ket_qua_tuoi_xe,
        ket_qua_vi_tri=ket_qua_vi_tri,
        ket_qua_tuoi_nan_nhan=ket_qua_tuoi_nan_nhan,
        bootstrap_tuoi=bootstrap_tuoi
    )

    print("\nDa xuat thanh cong 8 bieu do PNG.")
    logging.info("Da xuat 8 bieu do PNG")

    # 21. Xuat bao cao tong hop
    tom_tat = {
        "trang_thai": "Thanh cong",

        "du_lieu": {
            "so_dong_collisions": len(df_col),
            "so_dong_vehicles": len(df_veh),
            "so_dong_casualties": len(df_cas),
            "so_dong_bang_gop": len(df_hop_nhat),
            "so_cot_bang_gop": df_hop_nhat.shape[1]
        },

        "thong_ke_lam_sach": {
            cot: int(thong_ke[cot].sum())
            for cot in ("gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa")
        },
        "so_dong_tho": len(df_collisions) + len(df_vehicles) + len(df_casualties),
        "so_dong_sach": len(df_collisions_clean) + len(df_vehicles_clean) + len(df_casualties_clean),

        "ket_qua_phan_tich": {
            "tuoi_phuong_tien": json.loads(
                ket_qua_tuoi_xe["so_sanh"].to_json(
                    orient="records", force_ascii=False
                )
            ),
            "vi_tri_ngoi": json.loads(
                ket_qua_vi_tri["so_sanh"].to_json(
                    orient="records", force_ascii=False
                )
            ),
            "tuoi_nan_nhan": json.loads(
                ket_qua_tuoi_nan_nhan["bang_ket_qua_chinh"]
                .rename_axis("nhom_tuoi")
                .reset_index()
                .to_json(orient="records", force_ascii=False)
            )
        },

        "bootstrap": {
            "vi_tri_ngoi": json.loads(
                bootstrap_vi_tri.to_json(
                    orient="records", force_ascii=False
                )
            ),
            "tuoi_nan_nhan": {
                "so_lan_hop_le": int(so_lan_hop_le),
                "ket_qua": json.loads(
                    bootstrap_tuoi
                    .rename_axis("nhom_tuoi")
                    .reset_index()
                    .to_json(orient="records", force_ascii=False)
                )
            }
        }
    }

    tep_tom_tat = cau_hinh.duong_dan("tom_tat")
    tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)

    with open(tep_tom_tat, "w", encoding="utf-8") as f:
        json.dump(tom_tat, f, ensure_ascii=False, indent=4)

    print("\nDa xuat bao cao tong hop:", tep_tom_tat)
    logging.info("Da xuat bao cao tong hop")

    # 22. Ket thuc quy trinh
    thoi_gian = time.perf_counter() - bat_dau

    logging.info(
        "Hoan thanh quy trinh trong %.2f giay",
        thoi_gian
    )

    print(f"\nTong thoi gian thuc thi: {thoi_gian:.2f} giay")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        logging.exception("Chuong trinh gap loi")
        raise
