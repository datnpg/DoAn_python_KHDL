"""Phan tich ty le KSI theo tuoi phuong tien tren bang muc nan nhan."""
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang

NHOM_TUOI = ["0–5", "6–10", "11+"]
COT_BOI_CANH = ["vehicle_type", "age_band_of_casualty", "speed_limit",
                "collision_year", "casualty_class"]
COT_CAN_THIET = ["collision_index", "casualty_reference", "age_of_vehicle",
                "casualty_severity", *COT_BOI_CANH]


def _cot_doc(c: CauHinh) -> list[str]:
    """Giữ cột chọn mẫu và các biến phân tầng đang dùng."""
    boi_canh = c.lay("phan_tich.tuoi_phuong_tien.cot_boi_canh")
    bat_buoc = ["collision_index", "casualty_reference", "age_of_vehicle", "casualty_severity", "vehicle_type", "casualty_class", "collision_year"]
    return list(dict.fromkeys([*bat_buoc, *boi_canh]))


def _chuan_bi_mau(df: pd.DataFrame, c: CauHinh) -> tuple[pd.DataFrame, ...]:
    """Dung chung quy tac loc mau cho uoc luong diem va Bootstrap."""
    nam_dau = c.lay("phan_tich.nam_bat_dau")
    nam_cuoi = c.lay("phan_tich.nam_ket_thuc")
    ma_ksi = c.lay("phan_tich.ma_ksi")
    ma_thuong_tich = c.lay("lam_sach.casualties.ma_thuong_tich")
    nhom_tuoi = c.lay("phan_tich.tuoi_phuong_tien.nhan_nhom")
    moc_tuoi = c.lay("phan_tich.tuoi_phuong_tien.moc_chia_tuoi")
    boi_canh = c.lay("phan_tich.tuoi_phuong_tien.cot_boi_canh")
    cot_doc = _cot_doc(c)
    kiem_tra_bang(df, cot_doc)
    if df[cot_doc[:2]].isna().any().any() or df.duplicated(cot_doc[:2]).any():
        raise DuLieuError("Khoa nan nhan thieu hoac trung lap")

    mau = df[cot_doc].copy()
    for cot in cot_doc[2:]:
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

    # Năm vẫn giới hạn kỳ nghiên cứu khi không phân tầng theo năm.
    giu = du_tuoi["collision_year"].isin(range(nam_dau, nam_cuoi + 1))
    if "age_band_of_casualty" in boi_canh:
        giu &= du_tuoi["age_band_of_casualty"].isin(c.lay("lam_sach.casualties.nhom_tuoi"))
    if "speed_limit" in boi_canh:
        toc_do = du_tuoi["speed_limit"]
        giu &= toc_do.gt(c.lay("phan_tich.toc_do_lon_hon")) & toc_do.lt(float("inf"))
    du_boi_canh = du_tuoi.loc[giu].copy()
    return mau, du_tuoi, du_boi_canh, chat_luong, tong_the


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
    if type(so_mau_toi_thieu) is not int or so_mau_toi_thieu < 1:
        raise DuLieuError("so_mau_toi_thieu phai la so nguyen duong")
    nhom_tuoi = c.lay("phan_tich.tuoi_phuong_tien.nhan_nhom")
    boi_canh = c.lay("phan_tich.tuoi_phuong_tien.cot_boi_canh")
    mau, du_tuoi, du_boi_canh, chat_luong, tong_the = _chuan_bi_mau(df, c)
    tang = du_boi_canh.groupby([*boi_canh, "nhom_tuoi"], observed=True)["is_ksi"].agg(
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

def bootstrap_tuoi_phuong_tien(
    df: pd.DataFrame, ket_qua: dict, so_lan: int | None = None,
    random_state: int | None = None, *, cau_hinh: CauHinh | None = None,
) -> pd.DataFrame:
    """Tinh CI percentile 95% cua KSI chuan hoa va chenh lech theo tuoi xe.

    Tham so:
        df: Bang gop muc nan nhan da dung de tinh ket_qua.
        ket_qua: Ket qua phan tich_tuoi_phuong_tien tren cung du lieu.
        so_lan: So lan lay mau; mac dinh tu YAML.
        random_state: Seed khong am; mac dinh tu YAML.
        cau_hinh: Cau hinh phan tich.
    Tra ve:
        Ba dong theo nhom tuoi xe, gom uoc luong diem, can 95%, so vu,
        so lan hop le va so lan thu. Chênh lech tinh theo diem phan tram.
    Ngoai le:
        DuLieuError: Khi mau, ket qua, tham so sai hoac it hon hai lan hop le.
    """
    c = CauHinh() if cau_hinh is None else cau_hinh
    if so_lan is None:
        so_lan = c.lay("phan_tich.tuoi_phuong_tien.so_lan_bootstrap")
    if random_state is None:
        random_state = c.lay("seed")
    if type(so_lan) is not int or so_lan < 2:
        raise DuLieuError("So lan Bootstrap phai la so nguyen tu 2 tro len")
    if type(random_state) is not int or random_state < 0:
        raise DuLieuError("Random state phai la so nguyen khong am")

    nhom = c.lay("phan_tich.tuoi_phuong_tien.nhan_nhom")
    _, _, mau, _, _ = _chuan_bi_mau(df, c)
    boi_canh = c.lay("phan_tich.tuoi_phuong_tien.cot_boi_canh")
    tang = ket_qua["phan_tang"]
    if list(tang.columns[:len(boi_canh)]) != boi_canh or set(tang.columns) & set(COT_BOI_CANH) != set(boi_canh):
        raise DuLieuError("Cau hinh phan tang khong khop ket qua")
    mau = mau.merge(
        tang[boi_canh].assign(ma_tang=np.arange(len(tang))),
        on=boi_canh, how="inner", validate="many_to_one",
    )
    if len(mau) != ket_qua["so_nan_nhan_mau_chung"] or mau.empty:
        raise DuLieuError("Mau Bootstrap khong khop mau chung")
    ma_nhom = pd.Categorical(mau["nhom_tuoi"], categories=nhom).codes
    if (ma_nhom < 0).any():
        raise DuLieuError("Nhom tuoi xe Bootstrap khong hop le")
    vu, danh_sach_vu = pd.factorize(mau["collision_index"], sort=True)
    so_vu = len(danh_sach_vu)
    if so_vu < 2 or (vu < 0).any():
        raise DuLieuError("Bootstrap can it nhat hai vu tai nan hop le")

    k = len(nhom)
    so_o = len(tang) * k
    o = mau["ma_tang"].to_numpy(dtype=int) * k + ma_nhom
    ksi = mau["is_ksi"].to_numpy(dtype=int)
    n_goc = np.bincount(o, minlength=so_o).reshape(-1, k)
    ksi_goc = np.bincount(o, weights=ksi, minlength=so_o).reshape(-1, k)
    trong_so = tang["trong_so"].to_numpy(dtype=float)
    n_ky_vong = tang[[f"n_nhom_{i}" for i in range(1, k + 1)]].to_numpy()
    ksi_ky_vong = tang[[f"ksi_nhom_{i}" for i in range(1, k + 1)]].to_numpy()
    if (not np.array_equal(n_goc, n_ky_vong)
            or not np.array_equal(ksi_goc, ksi_ky_vong)
            or (n_goc == 0).any()
            or not np.allclose(trong_so, n_goc.sum(axis=1) / n_goc.sum())):
        raise DuLieuError("So dem hoac trong so Bootstrap khong khop ket qua")
    diem = 100 * trong_so @ (ksi_goc / n_goc)
    ss = ket_qua["so_sanh"].set_index("nhom_tuoi").loc[nhom]
    if not np.allclose(diem, ss["ty_le_chuan_hoa"]):
        raise DuLieuError("Uoc luong Bootstrap khong khop ty le chuan hoa")

    # Lay lai nguyen cum vu; co dinh tap tang va trong so mau chung ban dau.
    rng = np.random.default_rng(random_state)
    mau_lap = []
    for _ in range(so_lan):
        lap = np.bincount(rng.integers(so_vu, size=so_vu), minlength=so_vu)[vu]
        n = np.bincount(o, weights=lap, minlength=so_o).reshape(-1, k)
        if (n == 0).any():
            continue
        nang = np.bincount(o, weights=lap * ksi, minlength=so_o).reshape(-1, k)
        mau_lap.append(100 * trong_so @ (nang / n))
    if len(mau_lap) < 2:
        raise DuLieuError("Khong du hai lan Bootstrap hop le")

    ty_le = np.asarray(mau_lap)
    delta = ty_le - ty_le[:, [0]]
    duoi, tren = np.quantile(ty_le, [0.025, 0.975], axis=0)
    delta_duoi, delta_tren = np.quantile(delta, [0.025, 0.975], axis=0)
    return pd.DataFrame({
        "nhom_tuoi": nhom,
        "ty_le_ksi_chuan_hoa_pct": ss["ty_le_chuan_hoa"].to_numpy(),
        "ci_95_duoi_pct": duoi,
        "ci_95_tren_pct": tren,
        "delta_chuan_hoa_pp": ss["chenh_lech_ty_le_chuan_hoa"].to_numpy(),
        "ci_delta_95_duoi_pp": delta_duoi,
        "ci_delta_95_tren_pp": delta_tren,
        "so_vu": so_vu,
        "so_lan_hop_le": len(mau_lap),
        "so_lan_thu": so_lan,
    })
