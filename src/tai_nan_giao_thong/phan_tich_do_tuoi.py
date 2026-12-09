"""Phân tích tỷ lệ KSI theo nhóm tuổi nạn nhân."""

import numpy as np
import pandas as pd

from .lop_co_so import DuLieuError
from .tien_ich import kiem_tra_bang, kiem_tra_khoa

COT_KHOA = ["collision_index", "casualty_reference"]
COT_CAN_THIET = [
    *COT_KHOA, "age_of_casualty", "age_band_of_casualty",
    "casualty_severity", "casualty_class", "speed_limit", "collision_year",
]
COT_BOI_CANH = ["casualty_class", "speed_limit", "collision_year"]
COT_BO_SUNG = [
    "casualty_type", "sex_of_casualty", "vehicle_type", "road_type",
    "first_road_class", "light_conditions", "weather_conditions",
    "road_surface_conditions", "urban_or_rural_area",
    "casualty_injury_based", "collision_injury_based", "police_force",
]

KHOANG_TUOI = {
    1: (0, 5), 2: (6, 10), 3: (11, 15), 4: (16, 20),
    5: (21, 25), 6: (26, 35), 7: (36, 45), 8: (46, 55),
    9: (56, 65), 10: (66, 75), 11: (76, 120),
}
NHAN_NHOM_TUOI = {
    1: "0–5", 2: "6–10", 3: "11–15", 4: "16–20", 5: "21–25",
    6: "26–35", 7: "36–45", 8: "46–55", 9: "56–65",
    10: "66–75", 11: "76+",
}
GOP_NHOM_TUOI = {
    1: "0–15", 2: "0–15", 3: "0–15", 4: "16–25", 5: "16–25",
    6: "26–45", 7: "26–45", 8: "46–65", 9: "46–65",
    10: "66+", 11: "66+",
}
NHOM_TUOI = ["0–15", "16–25", "26–45", "46–65", "66+"]
NHOM_THAM_CHIEU = "26–45"
NGUONG_NHAY_CAM = (1, 5, 10, 20, 30, 50)


def chuan_bi_mau_do_tuoi(df: pd.DataFrame) -> pd.DataFrame:
    """Chọn nạn nhân có tuổi, mức thương tích và năm nghiên cứu hợp lệ."""
    kiem_tra_bang(df, COT_CAN_THIET)
    kiem_tra_khoa(df, COT_KHOA)

    cot_giu = COT_CAN_THIET + [cot for cot in COT_BO_SUNG if cot in df.columns]
    mau = df[cot_giu].copy()
    cot_so = [
        "age_of_casualty", "age_band_of_casualty", "casualty_severity",
        "casualty_class", "speed_limit", "collision_year",
    ]
    mau[cot_so] = mau[cot_so].apply(pd.to_numeric, errors="coerce")

    tuoi, ma_nhom = mau["age_of_casualty"], mau["age_band_of_casualty"]
    duoi = ma_nhom.map({k: v[0] for k, v in KHOANG_TUOI.items()})
    tren = ma_nhom.map({k: v[1] for k, v in KHOANG_TUOI.items()})
    hop_le = (
        tuoi.between(0, 120) & tuoi.mod(1).eq(0)
        & ma_nhom.isin(KHOANG_TUOI) & tuoi.ge(duoi) & tuoi.le(tren)
    ).fillna(False)
    mask = hop_le & mau["casualty_severity"].isin([1, 2, 3])
    mask &= mau["collision_year"].isin(range(2021, 2026))
    mau = mau.loc[mask].copy()
    if mau.empty:
        raise DuLieuError("Không có nạn nhân thỏa mãn tiêu chí nghiên cứu.")

    mau["is_ksi"] = mau["casualty_severity"].isin([1, 2]).astype("int8")
    mau["nhom_tuoi"] = pd.Categorical(
        mau["age_band_of_casualty"].map(GOP_NHOM_TUOI),
        categories=NHOM_TUOI, ordered=True,
    )
    return mau


def _lap_bang_n(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Đếm nạn nhân và KSI theo tổ hợp bối cảnh × nhóm tuổi."""
    mau = df.dropna(subset=COT_BOI_CANH)
    if mau.empty:
        raise DuLieuError("Không có quan sát đủ thông tin bối cảnh để phân tầng.")
    dem = (
        mau.groupby(COT_BOI_CANH + ["nhom_tuoi"], observed=True)["is_ksi"]
        .agg(so_nan_nhan="size", so_ksi="sum").reset_index()
    )
    bang_n = dem.pivot(index=COT_BOI_CANH, columns="nhom_tuoi", values="so_nan_nhan")
    bang_ksi = dem.pivot(index=COT_BOI_CANH, columns="nhom_tuoi", values="so_ksi")
    bang_n = bang_n.reindex(columns=NHOM_TUOI, fill_value=0).fillna(0).astype(int)
    bang_ksi = bang_ksi.reindex(index=bang_n.index, columns=NHOM_TUOI, fill_value=0).fillna(0).astype(int)
    return mau, bang_n, bang_ksi


def _chuan_hoa(
    df_mau: pd.DataFrame, df_boi_canh: pd.DataFrame,
    bang_n: pd.DataFrame, bang_ksi: pd.DataFrame, nguong: int,
) -> dict:
    """Tính tỷ lệ KSI thô và chuẩn hóa trên cùng các tầng đủ mẫu."""
    giu = bang_n.ge(nguong).all(axis=1)
    if not giu.any():
        raise DuLieuError(f"Không có tầng đạt ngưỡng n={nguong} ở cả 5 nhóm tuổi.")

    n, ksi = bang_n.loc[giu].astype(float), bang_ksi.loc[giu].astype(float)
    chi_so = pd.MultiIndex.from_frame(df_boi_canh[COT_BOI_CANH])
    mau_giu = df_boi_canh.loc[chi_so.isin(n.index)].copy()
    trong_so = n.sum(axis=1) / n.to_numpy().sum()
    p_chuan = ((ksi / n).mul(trong_so, axis=0)).sum(axis=0)
    p_tho = mau_giu.groupby("nhom_tuoi", observed=True)["is_ksi"].mean().reindex(NHOM_TUOI)
    p_tho_goc = df_mau.groupby("nhom_tuoi", observed=True)["is_ksi"].mean().reindex(NHOM_TUOI)
    delta_tho = 100 * (p_tho - p_tho.loc[NHOM_THAM_CHIEU])
    delta_chuan = 100 * (p_chuan - p_chuan.loc[NHOM_THAM_CHIEU])

    ket_qua = pd.DataFrame({
        "so_nan_nhan": mau_giu.groupby("nhom_tuoi", observed=True).size().reindex(NHOM_TUOI),
        "so_ksi": mau_giu.groupby("nhom_tuoi", observed=True)["is_ksi"].sum().reindex(NHOM_TUOI),
        "ty_le_ksi_tho_toan_mau_pct": 100 * p_tho_goc,
        "ty_le_ksi_tho_cung_mau_pct": 100 * p_tho,
        "ty_le_ksi_chuan_hoa_pct": 100 * p_chuan,
        "delta_tho_pp": delta_tho,
        "delta_chuan_hoa_pp": delta_chuan,
        "thay_doi_do_lon_pp": delta_chuan.abs() - delta_tho.abs(),
    })
    bang_trong_so = pd.DataFrame(
        {"tong_n_nhan": n.sum(axis=1), "trong_so": trong_so}
    ).sort_values("trong_so", ascending=False)
    return {
        "df": mau_giu, "bang_n": n, "bang_ksi": ksi,
        "bang_ket_qua": ket_qua, "bang_trong_so": bang_trong_so,
        "so_tang": len(n), "so_quan_sat": len(mau_giu),
        "ty_le_giu_mau_pct": 100 * len(mau_giu) / len(df_mau),
        "so_tang_hieu_dung": 1 / trong_so.pow(2).sum(),
    }


def _cluster_bootstrap(df: pd.DataFrame, ket_qua: pd.DataFrame,
                       so_lan: int, random_state: int) -> tuple[pd.DataFrame, int]:
    """Bootstrap theo collision_index, giữ cấu trúc tầng × nhóm tuổi."""
    cot_nhom = ["collision_index", *COT_BOI_CANH, "nhom_tuoi"]
    agg = df.groupby(cot_nhom, observed=True)["is_ksi"].agg(n="size", ksi="sum").reset_index()
    ma_cum, cum = pd.factorize(agg["collision_index"])
    ma_tang, tang = pd.factorize(pd.MultiIndex.from_frame(agg[COT_BOI_CANH]), sort=True)
    ma_nhom = agg["nhom_tuoi"].astype("string").map(dict(zip(NHOM_TUOI, range(5)))).to_numpy()
    mang_n, mang_ksi = agg["n"].to_numpy(float), agg["ksi"].to_numpy(float)
    rng = np.random.default_rng(random_state)
    mau_boot, delta_boot, thay_doi_boot = [], [], []

    for _ in range(so_lan):
        chon = rng.integers(0, len(cum), size=len(cum))
        tan_so = np.bincount(chon, minlength=len(cum))[ma_cum]
        boot_n = np.zeros((len(tang), 5))
        boot_ksi = np.zeros_like(boot_n)
        np.add.at(boot_n, (ma_tang, ma_nhom), mang_n * tan_so)
        np.add.at(boot_ksi, (ma_tang, ma_nhom), mang_ksi * tan_so)
        if (boot_n == 0).any():
            continue
        trong_so = boot_n.sum(axis=1) / boot_n.sum()
        p_chuan = ((boot_ksi / boot_n) * trong_so[:, None]).sum(axis=0)
        p_tho = boot_ksi.sum(axis=0) / boot_n.sum(axis=0)
        ref = NHOM_TUOI.index(NHOM_THAM_CHIEU)
        delta = 100 * (p_chuan - p_chuan[ref])
        thay_doi = np.abs(delta) - np.abs(100 * (p_tho - p_tho[ref]))
        mau_boot.append(100 * p_chuan)
        delta_boot.append(delta)
        thay_doi_boot.append(thay_doi)

    if not mau_boot:
        raise DuLieuError("Không có lần Cluster Bootstrap hợp lệ.")
    arr_p, arr_delta, arr_thay_doi = map(np.asarray, (mau_boot, delta_boot, thay_doi_boot))
    rows = []
    for i, nhom in enumerate(NHOM_TUOI):
        ci_p = np.quantile(arr_p[:, i], [0.025, 0.975])
        ci_delta = np.quantile(arr_delta[:, i], [0.025, 0.975])
        ci_thay_doi = np.quantile(arr_thay_doi[:, i], [0.025, 0.975])
        dong = ket_qua.loc[nhom]
        rows.append({
            "nhom_tuoi": nhom,
            "ty_le_ksi_chuan_hoa_pct": dong["ty_le_ksi_chuan_hoa_pct"],
            "ci_95_duoi_pct": ci_p[0], "ci_95_tren_pct": ci_p[1],
            "delta_chuan_hoa_pp": dong["delta_chuan_hoa_pp"],
            "ci_delta_duoi_pp": ci_delta[0], "ci_delta_tren_pp": ci_delta[1],
            "thay_doi_do_lon_pp": dong["thay_doi_do_lon_pp"],
            "ci_thay_doi_duoi_pp": ci_thay_doi[0],
            "ci_thay_doi_tren_pp": ci_thay_doi[1],
        })
    return pd.DataFrame(rows).set_index("nhom_tuoi"), len(mau_boot)


def phan_tich_do_tuoi(
    df: pd.DataFrame, nguong_chinh: int = 20,
    nguong_nhay_cam: tuple = NGUONG_NHAY_CAM,
    so_lan_bootstrap: int = 1000, random_state: int = 2026,
) -> dict:
    """Thống kê nhóm tuổi, chuẩn hóa trực tiếp và ước lượng KTC bằng Bootstrap."""
    if type(nguong_chinh) is not int or nguong_chinh < 1:
        raise ValueError("nguong_chinh phải là số nguyên dương.")
    if type(so_lan_bootstrap) is not int or so_lan_bootstrap < 1:
        raise ValueError("so_lan_bootstrap phải là số nguyên dương.")
    if not nguong_nhay_cam or any(type(x) is not int or x < 1 for x in nguong_nhay_cam):
        raise ValueError("nguong_nhay_cam phải chứa các số nguyên dương.")

    mau = chuan_bi_mau_do_tuoi(df)
    bang_11 = pd.crosstab(mau["age_band_of_casualty"], mau["casualty_severity"])
    bang_11 = bang_11.reindex(index=range(1, 12), columns=[1, 2, 3], fill_value=0)
    bang_11.columns = ["so_tu_vong", "so_thuong_tich_nghiem_trong", "so_thuong_tich_nhe"]
    bang_11["so_nan_nhan"] = bang_11.sum(axis=1)
    bang_11["so_ksi"] = bang_11["so_tu_vong"] + bang_11["so_thuong_tich_nghiem_trong"]
    bang_11["ty_le_ksi_pct"] = 100 * bang_11["so_ksi"] / bang_11["so_nan_nhan"].replace(0, np.nan)
    bang_11["ty_trong_pct"] = 100 * bang_11["so_nan_nhan"] / len(mau)
    bang_11.index = bang_11.index.map(NHAN_NHOM_TUOI)
    bang_11.index.name = "nhom_tuoi"

    bang_5 = mau.groupby("nhom_tuoi", observed=False)["is_ksi"].agg(
        so_nan_nhan="size", so_ksi="sum", ty_le_ksi_pct="mean"
    )
    bang_5["ty_le_ksi_pct"] *= 100
    bang_5["ty_trong_pct"] = 100 * bang_5["so_nan_nhan"] / len(mau)

    mau_boi_canh, bang_n, bang_ksi = _lap_bang_n(mau)
    cac_nguong = list(dict.fromkeys([*nguong_nhay_cam, nguong_chinh]))
    tong_quan, theo_tuoi = [], []
    for nguong in cac_nguong:
        try:
            kq = _chuan_hoa(mau, mau_boi_canh, bang_n, bang_ksi, nguong)
            tong_quan.append({
                "nguong_n": nguong, "so_tang_giu": kq["so_tang"],
                "so_quan_sat_giu": kq["so_quan_sat"],
                "ty_le_giu_mau_pct": kq["ty_le_giu_mau_pct"],
                "so_tang_hieu_dung": kq["so_tang_hieu_dung"],
            })
            for nhom, dong in kq["bang_ket_qua"].iterrows():
                theo_tuoi.append({
                    "nguong_n": nguong, "nhom_tuoi": nhom,
                    "ty_le_ksi_tho_cung_mau_pct": dong["ty_le_ksi_tho_cung_mau_pct"],
                    "ty_le_ksi_chuan_hoa_pct": dong["ty_le_ksi_chuan_hoa_pct"],
                    "delta_tho_pp": dong["delta_tho_pp"],
                    "delta_chuan_hoa_pp": dong["delta_chuan_hoa_pp"],
                    "thay_doi_do_lon_pp": dong["thay_doi_do_lon_pp"],
                })
        except DuLieuError:
            tong_quan.append({
                "nguong_n": nguong, "so_tang_giu": 0,
                "so_quan_sat_giu": 0, "ty_le_giu_mau_pct": 0,
                "so_tang_hieu_dung": np.nan,
            })

    chinh = _chuan_hoa(mau, mau_boi_canh, bang_n, bang_ksi, nguong_chinh)
    bootstrap, so_lan_hop_le = _cluster_bootstrap(
        chinh["df"], chinh["bang_ket_qua"], so_lan_bootstrap, random_state
    )
    return {
        "df_mau": mau, "bang_11_nhom": bang_11, "bang_5_nhom": bang_5,
        "bang_n": bang_n, "bang_ksi": bang_ksi,
        "bang_nhay_cam_tong_quan": pd.DataFrame(tong_quan),
        "bang_nhay_cam_theo_tuoi": pd.DataFrame(theo_tuoi),
        "bang_ket_qua_chinh": chinh["bang_ket_qua"],
        "bang_trong_so_chinh": chinh["bang_trong_so"],
        "bang_bootstrap": bootstrap, "df_chuan_hoa": chinh["df"],
        "so_tang_giu": chinh["so_tang"], "so_nan_nhan_giu": chinh["so_quan_sat"],
        "ty_le_giu_mau_pct": chinh["ty_le_giu_mau_pct"],
        "so_lan_bootstrap_hop_le": so_lan_hop_le,
    }
