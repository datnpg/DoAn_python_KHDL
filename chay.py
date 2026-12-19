"""Điểm chạy CLI: nạp -> làm sạch/ghép -> phân tích -> biểu đồ."""

import argparse
import json
import logging
from pathlib import Path
import platform
import sys
import time

import matplotlib
matplotlib.use("Agg")
import pandas as pd

from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.nap import BoNapDuLieu, luu_csv
from src.tai_nan_giao_thong.lam_sach import BoLamSachTuDong
from src.tai_nan_giao_thong.lop_co_so import DuLieuError
from src.tai_nan_giao_thong.thong_ke_lam_sach import ThongKeLamSach
from src.tai_nan_giao_thong.bieu_do import xuat_bieu_do
from src.tai_nan_giao_thong.lam_sach_collisions import chon_thuoc_tinh_collisions
from src.tai_nan_giao_thong.lam_sach_vehicles import chon_thuoc_tinh_vehicle
from src.tai_nan_giao_thong.lam_sach_casualties import BoLamSachCasualty
from src.tai_nan_giao_thong.ghep_bang import ghep_ba_bang, tao_bao_cao_chat_luong
from src.tai_nan_giao_thong.phan_tich_tuoi_phuong_tien import (
    phan_tich_tuoi_phuong_tien, bootstrap_tuoi_phuong_tien,
)
from src.tai_nan_giao_thong.phan_tich_vi_tri_ngoi import (
    phan_tich_vi_tri_ngoi, bootstrap_vi_tri_ngoi,
)
from src.tai_nan_giao_thong.phan_tich_do_tuoi_nan_nhan import PhanTichDoTuoi
from src.tai_nan_giao_thong.phan_tich import BoPhanTich


GOC = Path(__file__).resolve().parent
CAC_BANG = ("collisions", "vehicles", "casualties")
GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do")
CAC_LOI = ("gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa")

# Tên ảnh khớp với hàm xuat_bieu_do, tránh liệt kê nhầm ảnh cũ.
CAC_HINH = (
    "tuoi_phuong_tien/tuoi_phuong_tien_01_ksi_tong_the.png",
    "tuoi_phuong_tien/tuoi_phuong_tien_02_ksi_tho_chuan_hoa.png",
    "tuoi_phuong_tien/tuoi_phuong_tien_03_ksi_theo_tinh_trang_tuoi.png",
    "tuoi_phuong_tien/tuoi_phuong_tien_04_khoang_tin_cay_bootstrap.png",
    "vi_tri_ngoi/vi_tri_ngoi_ty_le_ksi.png",
    "tuoi_nan_nhan/tuoi_nan_nhan_01_ksi_theo_5_nhom_tuoi.png",
    "tuoi_nan_nhan/tuoi_nan_nhan_02_ksi_tho_va_chuan_hoa.png",
    "tuoi_nan_nhan/tuoi_nan_nhan_03_do_nhay_theo_nguong.png",
    "tuoi_nan_nhan/tuoi_nan_nhan_04_khoang_tin_cay_bootstrap.png",
)


def duong_dan_tuong_doi(tep: Path) -> str:
    """Đường dẫn thống nhất cho JSON, không phụ thuộc máy của thành viên."""
    return tep.resolve().relative_to(GOC).as_posix()


def thu_muc_trung_gian(cau_hinh: CauHinh) -> Path:
    return cau_hinh.duong_dan("interim") / "_chay"


def tep_trang_thai(cau_hinh: CauHinh, giai_doan: str) -> Path:
    return thu_muc_trung_gian(cau_hinh) / f"{giai_doan}.json"


def ghi_json(tep: Path, du_lieu: dict) -> None:
    """Ghi JSON UTF-8, không xuất NaN dưới dạng JSON không hợp lệ."""
    tep.parent.mkdir(parents=True, exist_ok=True)
    tam = tep.with_suffix(".tmp")
    tam.write_text(json.dumps(du_lieu, ensure_ascii=False, indent=2,
                              allow_nan=False) + "\n", encoding="utf-8")
    tam.replace(tep)


def doc_json(tep: Path, giai_doan: str) -> dict:
    if not tep.is_file():
        raise DuLieuError(f"Thieu {tep}. Hay chay --giai-doan {giai_doan} truoc.")
    return json.loads(tep.read_text(encoding="utf-8"))


def doc_trang_thai(cau_hinh: CauHinh, buoc: str) -> dict:
    """Chặn dùng lại kết quả trung gian thuộc cấu hình khác."""
    du_lieu = doc_json(tep_trang_thai(cau_hinh, buoc), buoc)
    if du_lieu.pop("ma_cau_hinh", None) != cau_hinh.ma_cau_hinh():
        raise DuLieuError("Cau hinh da thay doi hoac trang thai cu. Hay chay lai tat-ca.")
    return du_lieu


def doc_trung_gian(cau_hinh: CauHinh, tep: Path, giai_doan: str,
                  **kwargs) -> pd.DataFrame:
    if not tep.is_file():
        raise DuLieuError(f"Thieu {tep}. Hay chay --giai-doan {giai_doan} truoc.")
    try:
        return pd.read_csv(tep, **cau_hinh.lay("csv"), low_memory=False, **kwargs)
    except (OSError, ValueError) as loi:
        raise DuLieuError(f"Khong doc duoc {tep}: {loi}") from loi


def xoa_trang_thai_sau(cau_hinh: CauHinh, giai_doan: str) -> None:
    """Không dùng kết quả cũ nếu giai đoạn trước được chạy lại hoặc lỗi."""
    cau_hinh.duong_dan("chi_tiet").unlink(missing_ok=True)
    cau_hinh.duong_dan("tom_tat").unlink(missing_ok=True)
    for ten in GIAI_DOAN[GIAI_DOAN.index(giai_doan):]:
        tep_trang_thai(cau_hinh, ten).unlink(missing_ok=True)


def tao_ban_ghi(df: pd.DataFrame) -> list[dict]:
    """Chuyển kết quả Pandas sang JSON chuẩn (NA -> null)."""
    return json.loads(df.to_json(orient="records", force_ascii=False,
                                 double_precision=15))


def giai_doan_nap(cau_hinh: CauHinh) -> dict:
    """Đọc ba nguồn CSV theo YAML và lưu dữ liệu đã nạp."""
    bat_dau = time.perf_counter()
    bo_nap = BoNapDuLieu(cau_hinh)
    cac_bang = {}
    for ten in CAC_BANG:
        tep = cau_hinh.duong_dan(ten)
        try:
            df = bo_nap.nap_bang(tep, ten)
            if df.empty:
                raise DuLieuError("Tep chi co tieu de, khong co du lieu")
        except (OSError, ValueError, TypeError, DuLieuError) as loi:
            raise DuLieuError(f"Khong nap duoc {tep}: {loi}") from loi
        cac_bang[ten] = df
        luu_csv(df, thu_muc_trung_gian(cau_hinh) / f"{ten}_nap.csv",
                ghi_de=True, **cau_hinh.lay("csv"))
        logging.info("nap %s: tep=%s; vao=%d, ra=%d, loai=0; cot=%d",
                     ten, tep, len(df), len(df), len(df.columns))
    ghi_json(tep_trang_thai(cau_hinh, "nap"), {
        "ma_cau_hinh": cau_hinh.ma_cau_hinh(),
        "so_dong": {ten: len(df) for ten, df in cac_bang.items()},
        "thoi_gian": time.perf_counter() - bat_dau,
    })
    return cac_bang


def giai_doan_lam_sach(cau_hinh: CauHinh, cac_bang: dict | None = None
                        ) -> pd.DataFrame:
    """Làm sạch, thống kê 4 lỗi, chọn cột, ghép và xuất dữ liệu."""
    bat_dau = time.perf_counter()
    thong_tin_nap = doc_trang_thai(cau_hinh, "nap")
    if cac_bang is None:
        bo_nap = BoNapDuLieu(cau_hinh)
        cac_bang = {}
        for ten in CAC_BANG:
            tep = thu_muc_trung_gian(cau_hinh) / f"{ten}_nap.csv"
            try:
                cac_bang[ten] = bo_nap.nap_bang(tep, ten)
            except (OSError, ValueError, DuLieuError) as loi:
                raise DuLieuError(f"Khong doc duoc {tep}; hay chay nap: {loi}") from loi
    bo_lam_sach = BoLamSachTuDong(cau_hinh)
    cac_bang_sach = {}
    thong_ke = []
    for ten, df in cac_bang.items():
        try:
            sach = bo_lam_sach.lam_sach(df)
            dem = ThongKeLamSach(cau_hinh, ten).dem(df, sach)
        except (ValueError, TypeError, DuLieuError) as loi:
            raise DuLieuError(f"Loi lam sach {ten}: {loi}") from loi
        cac_bang_sach[ten] = sach
        thong_ke.append({"bang": ten.capitalize(), **dem})
        logging.info("lam-sach %s: vao=%d, ra=%d, loai=%d; thong_ke=%s",
                     ten, len(df), len(sach), len(df) - len(sach), dem)

    thong_ke = pd.DataFrame(thong_ke)
    tep_thong_ke = cau_hinh.duong_dan("bang") / "thong_ke_lam_sach.csv"
    luu_csv(thong_ke, tep_thong_ke, ghi_de=True, **cau_hinh.lay("csv"))

    df_col = chon_thuoc_tinh_collisions(cac_bang_sach["collisions"], cau_hinh=cau_hinh)
    df_veh = chon_thuoc_tinh_vehicle(cac_bang_sach["vehicles"], cau_hinh=cau_hinh)
    df_cas = BoLamSachCasualty(cau_hinh).chon_thuoc_tinh(cac_bang_sach["casualties"])
    for df, ten in [(df_col, "collisions"), (df_veh, "vehicles"), (df_cas, "casualties")]:
        luu_csv(df, cau_hinh.duong_dan(f"{ten}_sach"), ghi_de=True, **cau_hinh.lay("csv"))
        logging.info("chon cot %s: %d cot -> %d cot, %d dong", ten,
                     len(cac_bang_sach[ten].columns), len(df.columns), len(df))

    df_hop_nhat = ghep_ba_bang(
        df_casualties=df_cas, df_vehicles=df_veh, df_collisions=df_col,
        how=cau_hinh.lay("ghep_bang.how"),
        strict_keys=cau_hinh.lay("ghep_bang.strict_keys"),
    )
    bao_cao = tao_bao_cao_chat_luong(df_cas, df_veh, df_col, df_hop_nhat)
    luu_csv(df_hop_nhat, cau_hinh.duong_dan("bang_gop"), ghi_de=True,
            **cau_hinh.lay("csv"))
    ghi_json(cau_hinh.duong_dan("bao_cao_chat_luong"), bao_cao)
    logging.info("ghep bang: vao=%d, ra=%d, loai=%d; how=%s; khoa_mo_coi=%s",
                 len(df_cas), len(df_hop_nhat), len(df_cas) - len(df_hop_nhat),
                 cau_hinh.lay("ghep_bang.how"), bao_cao["khoa_mo_coi"])

    ghi_json(tep_trang_thai(cau_hinh, "lam-sach"), {
        "ma_cau_hinh": cau_hinh.ma_cau_hinh(),
        "so_dong_tho": sum(len(df) for df in cac_bang.values()),
        "so_dong_sach": sum(len(df) for df in cac_bang_sach.values()),
        "thong_ke_lam_sach": {cot: int(thong_ke[cot].sum()) for cot in CAC_LOI},
        "du_lieu": {
            "so_dong_collisions": len(df_col), "so_dong_vehicles": len(df_veh),
            "so_dong_casualties": len(df_cas), "so_dong_bang_gop": len(df_hop_nhat),
            "so_cot_bang_gop": len(df_hop_nhat.columns),
        },
        "bang": [duong_dan_tuong_doi(tep_thong_ke)],
        "thoi_gian_chay_giay": thong_tin_nap["thoi_gian"] + time.perf_counter() - bat_dau,
    })
    return df_hop_nhat


def giai_doan_phan_tich(cau_hinh: CauHinh, df_hop_nhat: pd.DataFrame | None = None
                         ) -> None:
    """Phân tích, độ nhạy và Cluster Bootstrap, lưu bảng CSV."""
    bat_dau = time.perf_counter()
    tom_tat = doc_trang_thai(cau_hinh, "lam-sach")
    if df_hop_nhat is None:
        df_hop_nhat = doc_trung_gian(
            cau_hinh, cau_hinh.duong_dan("bang_gop"), "lam-sach",
            dtype={"collision_index": "string"},
        )
    if len(df_hop_nhat) != tom_tat["du_lieu"]["so_dong_bang_gop"]:
        raise DuLieuError("So dong bang_gop.csv khong khop; hay chay lai lam-sach.")

    def luu_bang(df, tep, **kwargs):
        luu_csv(df, tep, **kwargs)
        tom_tat["bang"].append(duong_dan_tuong_doi(tep))
        logging.info("Xuat bang %s: %d dong, %d cot", tep, len(df), len(df.columns))

    # 8. Doc cau hinh phan tich
    so_mau_toi_thieu = cau_hinh.lay(
        "phan_tich.so_mau_toi_thieu"
    )

    csv_cfg = cau_hinh.lay("csv")

    # 9. Phan tich tuoi phuong tien
    ket_qua_tuoi_xe = phan_tich_tuoi_phuong_tien(
        df_hop_nhat,
        so_mau_toi_thieu=so_mau_toi_thieu,
        cau_hinh=cau_hinh,
    )

    logging.info("Ket qua phan tich tuoi phuong tien:")
    logging.info("\n%s", ket_qua_tuoi_xe["so_sanh"])

    # 10. Phan tich vi tri ngoi
    ket_qua_vi_tri = phan_tich_vi_tri_ngoi(
        df_hop_nhat,
        so_mau_toi_thieu=so_mau_toi_thieu,
        cau_hinh=cau_hinh,
    )

    logging.info("Ket qua phan tich vi tri ngoi:")
    logging.info("\n%s", ket_qua_vi_tri["so_sanh"])

    # 11. Phan tich tuoi nan nhan
    bo_phan_tich_tuoi = PhanTichDoTuoi(cau_hinh)

    ket_qua_tuoi_nan_nhan = bo_phan_tich_tuoi.phan_tich(
        df_hop_nhat
    )

    logging.info("Ket qua phan tich tuoi nan nhan:")
    logging.info("\n%s", ket_qua_tuoi_nan_nhan["bang_ket_qua_chinh"])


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
        luu_bang(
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
        luu_bang(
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

        luu_bang(
            bang.reset_index(),
            thu_muc_tuoi_nan_nhan / f"tuoi_nan_nhan_{ten}.csv",
            ghi_de=True,
            **csv_cfg
        )

    logging.info("Da phan tich thanh cong ca ba huong.")
    logging.info("Da xuat 14 bang thong ke chinh.")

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
        100 * bao_cao_mau["so_nan_nhan"].iloc[1:] / n_du_dieu_kien
    )

    luu_bang(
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
                else phan_tich_tuoi_phuong_tien(df_hop_nhat, n, cau_hinh=cau_hinh)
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
            logging.info("Bo qua nguong %d: %s", n, loi)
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

    luu_bang(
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
                else phan_tich_vi_tri_ngoi(df_hop_nhat, n, cau_hinh=cau_hinh)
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
            logging.info("Bo qua nguong %d: %s", n, loi)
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

    luu_bang(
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
        luu_bang(
            ket_qua_tuoi_nan_nhan[ten],
            thu_muc_tuoi_nan_nhan / f"tuoi_nan_nhan_{ten}.csv",
            ghi_de=True,
            **csv_cfg
        )

    logging.info("Da hoan thanh phan tich do nhay.")
    logging.info("Da xuat them 4 bang thong ke.")
    logging.info("Hoan thanh phan tich do nhay")

    # Cluster Bootstrap tuoi phuong tien
    logging.info("Dang thuc hien Bootstrap tuoi phuong tien...")
    bootstrap_tuoi_xe = bootstrap_tuoi_phuong_tien(
        df_hop_nhat, ket_qua_tuoi_xe, cau_hinh=cau_hinh
    )
    luu_bang(bootstrap_tuoi_xe, thu_muc_tuoi_xe / "tuoi_phuong_tien_bootstrap.csv",
             ghi_de=True, **csv_cfg)
    logging.info("\n%s", bootstrap_tuoi_xe)

    # 18. Cluster Bootstrap vi tri ngoi
    logging.info("Dang thuc hien Bootstrap vi tri ngoi...")

    bootstrap_vi_tri = bootstrap_vi_tri_ngoi(
        df_hop_nhat,
        ket_qua_vi_tri,
        so_lan=cau_hinh.lay(
            "phan_tich.vi_tri_ngoi.so_lan_bootstrap"
        ),
        random_state=cau_hinh.lay("seed"),
        cau_hinh=cau_hinh,
    )

    luu_bang(
        bootstrap_vi_tri,
        thu_muc_vi_tri / "vi_tri_ngoi_bootstrap.csv",
        ghi_de=True,
        **csv_cfg
    )

    logging.info("\n%s", bootstrap_vi_tri)

    # 19. Cluster Bootstrap tuoi nan nhan
    logging.info("Dang thuc hien Bootstrap tuoi nan nhan...")

    bootstrap_tuoi, so_lan_hop_le = (
        bo_phan_tich_tuoi.bootstrap(
            ket_qua_tuoi_nan_nhan
        )
    )

    luu_bang(
        bootstrap_tuoi.rename_axis("nhom_tuoi").reset_index(),
        thu_muc_tuoi_nan_nhan / "tuoi_nan_nhan_bang_bootstrap.csv",
        ghi_de=True,
        **csv_cfg
    )

    logging.info("\n%s", bootstrap_tuoi)
    logging.info("So lan Bootstrap tuoi nan nhan hop le: %d", so_lan_hop_le)

    logging.info("Da hoan thanh Cluster Bootstrap.")
    logging.info("Da xuat them 3 bang thong ke.")
    logging.info("Hoan thanh Cluster Bootstrap")


    # Ghi kết quả và nhật ký mẫu (không chạy lại Bootstrap để vẽ biểu đồ).
    for ten, n_vao, n_ra in (
        ("tuoi_phuong_tien", len(df_hop_nhat), ket_qua_tuoi_xe["so_nan_nhan_mau_chung"]),
        ("vi_tri_ngoi", len(df_hop_nhat), ket_qua_vi_tri["so_nan_nhan_mau_chung"]),
        ("tuoi_nan_nhan", n_ban_dau, n_mau_chung),
    ):
        logging.info("phan-tich %s: vao=%d, ra=%d, loai=%d; loc dieu kien va tang du mau",
                     ten, n_vao, n_ra, n_vao - n_ra)

    # Mục 5.4: ket_qua phải gồm ít nhất 3 giá trị số/chuỗi trả lời câu hỏi.
    # Giữ toàn bộ bảng chi tiết ở khóa riêng, tương thích báo cáo cũ.
    tuoi_ss = ket_qua_tuoi_nan_nhan["bang_ket_qua_chinh"]
    tom_tat["ket_qua"] = BoPhanTich(cau_hinh).tom_tat_ket_qua(
        ket_qua_tuoi_xe, ket_qua_vi_tri, ket_qua_tuoi_nan_nhan
    )
    tom_tat["ket_qua_phan_tich"] = {
        "tuoi_phuong_tien": tao_ban_ghi(ket_qua_tuoi_xe["so_sanh"]),
        "vi_tri_ngoi": tao_ban_ghi(ket_qua_vi_tri["so_sanh"]),
        "tuoi_nan_nhan": tao_ban_ghi(tuoi_ss.rename_axis("nhom_tuoi").reset_index()),
    }
    tom_tat["bootstrap"] = {
        "tuoi_phuong_tien": tao_ban_ghi(bootstrap_tuoi_xe),
        "vi_tri_ngoi": tao_ban_ghi(bootstrap_vi_tri),
        "tuoi_nan_nhan": {
            "random_state": cau_hinh.lay("phan_tich.tuoi_nan_nhan.random_state"),
            "so_lan_hop_le": int(so_lan_hop_le),
            "ket_qua": tao_ban_ghi(bootstrap_tuoi.rename_axis("nhom_tuoi").reset_index()),
        },
    }
    tom_tat["thoi_gian_chay_giay"] += time.perf_counter() - bat_dau
    tom_tat["ma_cau_hinh"] = cau_hinh.ma_cau_hinh()
    ghi_json(tep_trang_thai(cau_hinh, "phan-tich"), tom_tat)


def giai_doan_bieu_do(cau_hinh: CauHinh) -> None:
    """Chỉ đọc kết quả CSV đã có để vẽ 9 PNG, không phân tích lại."""
    bat_dau = time.perf_counter()
    tom_tat = doc_trang_thai(cau_hinh, "phan-tich")

    def doc_bang(nhom, ten, index=None):
        tep = cau_hinh.duong_dan("bang") / nhom / f"{nhom}_{ten}.csv"
        return doc_trung_gian(
            cau_hinh, tep, "phan-tich",
            index_col=index
)

    tuoi_xe = {ten: doc_bang("tuoi_phuong_tien", ten)
               for ten in ("tong_the", "so_sanh", "chat_luong", "bootstrap")}
    vi_tri = {
        "tong_the": doc_bang("vi_tri_ngoi", "tong_the", "vi_tri"),
        "so_sanh": doc_bang("vi_tri_ngoi", "so_sanh"),
    }
    tuoi = {ten: doc_bang("tuoi_nan_nhan", ten, "nhom_tuoi")
            for ten in ("bang_5_nhom", "bang_ket_qua_chinh")}
    tuoi["bang_nhay_cam_tong_quan"] = doc_bang("tuoi_nan_nhan", "bang_nhay_cam_tong_quan")
    bootstrap_tuoi = doc_bang("tuoi_nan_nhan", "bang_bootstrap", "nhom_tuoi")
    xuat_bieu_do(cau_hinh, tuoi_xe, vi_tri, tuoi, bootstrap_tuoi)

    # Kiểm tra các đường dẫn trước khi công bố trạng thái thành công.
    hinh = [cau_hinh.duong_dan("hinh") / ten for ten in CAC_HINH]
    for tep in hinh + [GOC / ten for ten in tom_tat["bang"]]:
        if not tep.is_file() or tep.stat().st_size == 0:
            raise DuLieuError(f"Thieu hoac rong tep ket qua: {tep}")
    tom_tat.update({
        "nhom": cau_hinh["do_an.nhom"],
        "thanh_vien": cau_hinh["do_an.thanh_vien"],
        "cau_hoi": cau_hinh["do_an.cau_hoi"],
        "nguon_du_lieu": [
            {"ten": ten, "loai": "csv", "duong_dan": duong_dan_tuong_doi(cau_hinh.duong_dan(ten))}
            for ten in CAC_BANG
        ],
        "hinh": [duong_dan_tuong_doi(tep) for tep in hinh],
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(tom_tat["thoi_gian_chay_giay"]
                                    + time.perf_counter() - bat_dau, 2),
    })
    chi_tiet = {ten: tom_tat.pop(ten) for ten in ("du_lieu", "ket_qua_phan_tich", "bootstrap")}
    chi_tiet["trang_thai"] = "Thanh cong"
    tep_tom_tat = cau_hinh.duong_dan("tom_tat")
    ghi_json(tep_tom_tat, tom_tat)
    try:
        ghi_json(cau_hinh.duong_dan("chi_tiet"), chi_tiet)
    except (OSError, TypeError, ValueError):
        tep_tom_tat.unlink(missing_ok=True)
        raise
    logging.info("bieu-do: da xuat %d anh PNG va %s", len(hinh), cau_hinh.duong_dan("tom_tat"))


def main(argv: list[str] | None = None) -> int:
    """CLI: trả mã 0 khi thành công, 1 khi chạy lỗi; argparse trả 2 nếu sai tham số."""
    parser = argparse.ArgumentParser(description="Do an phan tich tai nan giao thong")
    parser.add_argument("--giai-doan", choices=("tat-ca", *GIAI_DOAN),
                        default="tat-ca", help="Giai doan can chay (mac dinh: tat-ca)")
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml", help="Tep cau hinh YAML")
    args = parser.parse_args(argv)
    giai_doan = "cau-hinh"
    tep_log = None
    try:
        cau_hinh = CauHinh(args.cau_hinh)
        cac_giai_doan = GIAI_DOAN if args.giai_doan == "tat-ca" else (args.giai_doan,)
        xoa_trang_thai_sau(cau_hinh, cac_giai_doan[0])
        tep_log = cau_hinh.duong_dan("nhat_ky")
        tep_log.parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(filename=tep_log, filemode="a", encoding="utf-8",
                            level=cau_hinh.lay("nhat_ky.muc"),
                            format="%(asctime)s | %(levelname)s | %(message)s", force=True)
        logging.info("Bat dau: giai_doan=%s, cau_hinh=%r", args.giai_doan, cau_hinh)
        cac_bang = df_hop_nhat = None
        for giai_doan in cac_giai_doan:
            bat_dau = time.perf_counter()
            logging.info("Bat dau giai doan %s", giai_doan)
            if giai_doan == "nap":
                cac_bang = giai_doan_nap(cau_hinh)
            elif giai_doan == "lam-sach":
                df_hop_nhat = giai_doan_lam_sach(cau_hinh, cac_bang)
                cac_bang = None
            elif giai_doan == "phan-tich":
                giai_doan_phan_tich(cau_hinh, df_hop_nhat)
                df_hop_nhat = None
            else:
                giai_doan_bieu_do(cau_hinh)
            logging.info("Hoan thanh %s: %.2f giay", giai_doan, time.perf_counter() - bat_dau)
            print(f"[xong] {giai_doan}", flush=True)
        return 0
    except Exception as loi:
        # Ghi traceback chi vao log; console chi hien mot thong bao ro rang.
        if tep_log is not None and any(isinstance(h, logging.FileHandler)
                                      for h in logging.getLogger().handlers):
            logging.exception("Loi giai doan %s", giai_doan)
        # backslashreplace tránh lỗi console Windows khi thông báo chứa Unicode.
        thong_bao = f"Loi giai doan {giai_doan}: {loi}"
        encoding = sys.stderr.encoding or "utf-8"
        print(thong_bao.encode(encoding, errors="backslashreplace").decode(encoding),
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
