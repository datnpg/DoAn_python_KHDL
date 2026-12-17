"""Phan tich ty le KSI theo tuoi phuong tien tren bang muc nan nhan."""
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang

NHOM_TUOI = ["0–5", "6–10", "11+"]
COT_BOI_CANH = ["vehicle_type", "age_band_of_casualty", "speed_limit",
                "collision_year", "casualty_class"]
COT_CAN_THIET = ["collision_index", "casualty_reference", "age_of_vehicle",
                "casualty_severity", *COT_BOI_CANH]


def phan_tich_tuoi_phuong_tien(
    df: pd.DataFrame, so_mau_toi_thieu: int | None = None,
    *, cau_hinh: CauHinh | None = None,
) -> dict:
    """So sanh KSI tho va chuan hoa truc tiep tren cung mau co boi canh.

    Tham so:
        df: Bang ghep muc nan nhan.
        so_mau_toi_thieu: So nguoi toi thieu moi nhom trong tang, mac dinh theo YAML.
        cau_hinh: Cau hinh phan tich.
    Tra ve:
        Cac bang tong the, so sanh, phan tang, chat luong va so dem mau.
    Ngoai le:
        DuLieuError: Khi du lieu, nguong mau hoac mau giu lai khong hop le.
    """
    c = CauHinh() if cau_hinh is None else cau_hinh
    if so_mau_toi_thieu is None:
        so_mau_toi_thieu = c.lay("phan_tich.so_mau_toi_thieu")
    nam_dau = c.lay("phan_tich.nam_bat_dau")
    nam_cuoi = c.lay("phan_tich.nam_ket_thuc")
    ma_ksi = c.lay("phan_tich.ma_ksi")
    ma_thuong_tich = c.lay("lam_sach.casualties.ma_thuong_tich")
    nhom_tuoi = c.lay("phan_tich.tuoi_phuong_tien.nhan_nhom")
    moc_tuoi = c.lay("phan_tich.tuoi_phuong_tien.moc_chia_tuoi")
    kiem_tra_bang(df, COT_CAN_THIET)
    if type(so_mau_toi_thieu) is not int or so_mau_toi_thieu < 1:
        raise DuLieuError("so_mau_toi_thieu phai la so nguyen duong")
    if df[COT_CAN_THIET[:2]].isna().any().any() or df.duplicated(COT_CAN_THIET[:2]).any():
        raise DuLieuError("Khoa nan nhan thieu hoac trung lap")

    mau = df[COT_CAN_THIET].copy()
    for cot in COT_CAN_THIET[2:]:
        mau[cot] = pd.to_numeric(mau[cot], errors="coerce")
    # Chi phan tich lai xe va hanh khach o to/taxi; khong gan tuoi xe cho nguoi di bo.
    mau = mau.loc[mau["vehicle_type"].isin(c.lay("phan_tich.ma_xe_o_to_taxi"))
                  & mau["casualty_class"].isin(c.lay("phan_tich.ma_lai_xe_hanh_khach"))
                  & mau["casualty_severity"].isin(ma_thuong_tich)].copy()
    if mau.empty:
        raise DuLieuError("Khong co nan nhan o to/taxi hop le")
    mau["is_ksi"] = mau["casualty_severity"].isin(ma_ksi).astype(int)
    tuoi = mau["age_of_vehicle"]
    # Tuoi xe bat thuong va tuoi toi thieu duoc dinh nghia trong YAML.
    hop_le = (
        tuoi.ge(c.lay("lam_sach.vehicles.tuoi_toi_thieu"))
        & ~tuoi.isin(c.lay("lam_sach.vehicles.tuoi_xe_bat_thuong"))
        & tuoi.mod(1).eq(0)
        & tuoi.lt(float("inf"))
    )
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
    du_tuoi["nhom_tuoi"] = pd.cut(du_tuoi.age_of_vehicle, moc_tuoi, labels=nhom_tuoi)
    tong_the = du_tuoi.groupby("nhom_tuoi", observed=False)["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum")
    tong_the["ty_le_ksi"] = 100 * tong_the.so_ksi / tong_the.so_nan_nhan.replace(0, float("nan"))

    du_boi_canh = du_tuoi.loc[
        du_tuoi.age_band_of_casualty.isin(c.lay("lam_sach.casualties.nhom_tuoi"))
        & du_tuoi.speed_limit.gt(c.lay("phan_tich.toc_do_lon_hon"))
        & du_tuoi.speed_limit.lt(float("inf"))
        & du_tuoi.collision_year.isin(range(nam_dau, nam_cuoi + 1))].copy()
    tang = du_boi_canh.groupby([*COT_BOI_CANH, "nhom_tuoi"], observed=True)["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum").unstack("nhom_tuoi", fill_value=0)
    tang = tang.reindex(columns=pd.MultiIndex.from_product(
        [["so_nan_nhan", "so_ksi"], nhom_tuoi], names=[None, "nhom_tuoi"]), fill_value=0)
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
    }).reindex(nhom_tuoi)
    so_sanh.index.name = "nhom_tuoi"
    for cot in ["ty_le_tho", "ty_le_chuan_hoa"]:
        so_sanh["chenh_lech_" + cot] = so_sanh[cot] - so_sanh[cot].iloc[0]

    bang_tang = pd.DataFrame(index=tang.index)
    for i, nhom in enumerate(nhom_tuoi, 1):
        bang_tang[f"n_nhom_{i}"] = n[nhom]
        bang_tang[f"ksi_nhom_{i}"] = ksi[nhom]
        bang_tang[f"ty_le_nhom_{i}"] = ty_le[nhom]
        if i > 1:
            bang_tang[f"chenh_lech_nhom_{i}_so_voi_1"] = ty_le[nhom] - ty_le[nhom_tuoi[0]]
    bang_tang["trong_so"] = trong_so
    return {"tong_the": tong_the.reset_index(), "so_sanh": so_sanh.reset_index(),
            "phan_tang": bang_tang.reset_index(), "chat_luong": chat_luong.reset_index(),
            "so_dong_bang_gop": len(df), "so_nan_nhan_eligible": len(mau),
            "so_nan_nhan_du_tuoi": len(du_tuoi),
            "so_nan_nhan_du_boi_canh": len(du_boi_canh),
            "so_nan_nhan_mau_chung": int(n.to_numpy().sum()), "so_tang_du_mau": len(tang)}
