"""Phan tich ty le KSI theo tuoi phuong tien tren bang muc nan nhan."""
import pandas as pd

from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang

NHOM_TUOI = ["0–5", "6–10", "11+"]
COT_BOI_CANH = ["vehicle_type", "age_band_of_casualty", "speed_limit",
                "collision_year", "casualty_class"]
COT_CAN_THIET = ["collision_index", "casualty_reference", "age_of_vehicle",
                "casualty_severity", *COT_BOI_CANH]


def phan_tich_tuoi_phuong_tien(df: pd.DataFrame, so_mau_toi_thieu: int = 30) -> dict:
    """So sanh KSI tho va chuan hoa truc tiep tren cung mau co boi canh."""
    kiem_tra_bang(df, COT_CAN_THIET)
    if type(so_mau_toi_thieu) is not int or so_mau_toi_thieu < 1:
        raise ValueError("so_mau_toi_thieu phai la so nguyen duong")
    if df[COT_CAN_THIET[:2]].isna().any().any() or df.duplicated(COT_CAN_THIET[:2]).any():
        raise DuLieuError("Khoa nan nhan thieu hoac trung lap")

    mau = df[COT_CAN_THIET].copy()
    for cot in COT_CAN_THIET[2:]:
        mau[cot] = pd.to_numeric(mau[cot], errors="coerce")
    # Chi phan tich lai xe va hanh khach o to/taxi; khong gan tuoi xe cho nguoi di bo.
    mau = mau.loc[mau["vehicle_type"].isin([8, 9])
                  & mau["casualty_class"].isin([1, 2])
                  & mau["casualty_severity"].isin([1, 2, 3])].copy()
    if mau.empty:
        raise DuLieuError("Khong co nan nhan o to/taxi hop le")
    mau["is_ksi"] = mau["casualty_severity"].isin([1, 2]).astype(int)
    tuoi = mau["age_of_vehicle"]
    # 2023 la gia tri bat thuong da duoc xu ly trong lam_sach_vehicles.py.
    hop_le = tuoi.ge(0) & tuoi.ne(2023) & tuoi.mod(1).eq(0) & tuoi.lt(float("inf"))
    hop_le = hop_le.fillna(False)
    mau["trang_thai_tuoi"] = hop_le.map({True: "Có tuổi hợp lệ", False: "Thiếu/không hợp lệ"})
    chat_luong = mau.groupby("trang_thai_tuoi")["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum").reindex(
        ["Có tuổi hợp lệ", "Thiếu/không hợp lệ"], fill_value=0)
    chat_luong["ty_le_ksi"] = 100 * chat_luong.so_ksi / chat_luong.so_nan_nhan.replace(0, float("nan"))
    chat_luong["ty_le_mau"] = 100 * chat_luong.so_nan_nhan / len(mau)
    du_tuoi = mau.loc[hop_le].copy()
    if du_tuoi.empty:
        raise DuLieuError("Khong co tuoi phuong tien hop le")
    du_tuoi["nhom_tuoi"] = pd.cut(du_tuoi.age_of_vehicle, [-1, 5, 10, float("inf")],
                                 labels=NHOM_TUOI)
    tong_the = du_tuoi.groupby("nhom_tuoi", observed=False)["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum")
    tong_the["ty_le_ksi"] = 100 * tong_the.so_ksi / tong_the.so_nan_nhan.replace(0, float("nan"))

    du_boi_canh = du_tuoi.loc[
        du_tuoi.age_band_of_casualty.isin(range(1, 12))
        & du_tuoi.speed_limit.gt(0) & du_tuoi.speed_limit.lt(float("inf"))
        & du_tuoi.collision_year.isin(range(2021, 2026))].copy()
    tang = du_boi_canh.groupby([*COT_BOI_CANH, "nhom_tuoi"], observed=True)["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum").unstack("nhom_tuoi", fill_value=0)
    tang = tang.reindex(columns=pd.MultiIndex.from_product(
        [["so_nan_nhan", "so_ksi"], NHOM_TUOI], names=[None, "nhom_tuoi"]), fill_value=0)
    n = tang["so_nan_nhan"]
    tang = tang.loc[n.ge(so_mau_toi_thieu).all(axis=1)]
    if tang.empty:
        raise DuLieuError("Khong co tang du mau o ca ba nhom tuoi")
    n, ksi = tang["so_nan_nhan"], tang["so_ksi"]
    ty_le = 100 * ksi / n
    trong_so = n.sum(axis=1) / n.to_numpy().sum()
    so_sanh = pd.DataFrame({
        "so_nan_nhan": n.sum(), "so_ksi": ksi.sum(),
        "ty_le_tho": 100 * ksi.sum() / n.sum(),
        "ty_le_chuan_hoa": ty_le.mul(trong_so, axis=0).sum()
    }).reindex(NHOM_TUOI)
    so_sanh.index.name = "nhom_tuoi"
    for cot in ["ty_le_tho", "ty_le_chuan_hoa"]:
        so_sanh["chenh_lech_" + cot] = so_sanh[cot] - so_sanh[cot].iloc[0]

    bang_tang = pd.DataFrame(index=tang.index)
    for i, nhom in enumerate(NHOM_TUOI, 1):
        bang_tang[f"n_nhom_{i}"] = n[nhom]
        bang_tang[f"ksi_nhom_{i}"] = ksi[nhom]
        bang_tang[f"ty_le_nhom_{i}"] = ty_le[nhom]
        if i > 1:
            bang_tang[f"chenh_lech_nhom_{i}_so_voi_1"] = ty_le[nhom] - ty_le[NHOM_TUOI[0]]
    bang_tang["trong_so"] = trong_so
    return {"tong_the": tong_the.reset_index(), "so_sanh": so_sanh.reset_index(),
            "phan_tang": bang_tang.reset_index(), "chat_luong": chat_luong.reset_index(),
            "so_dong_bang_gop": len(df), "so_nan_nhan_eligible": len(mau),
            "so_nan_nhan_du_tuoi": len(du_tuoi),
            "so_nan_nhan_du_boi_canh": len(du_boi_canh),
            "so_nan_nhan_mau_chung": int(n.to_numpy().sum()), "so_tang_du_mau": len(tang)}
